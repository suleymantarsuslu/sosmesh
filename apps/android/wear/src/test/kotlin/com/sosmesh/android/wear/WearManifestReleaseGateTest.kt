package com.sosmesh.android.wear

import android.Manifest
import android.content.pm.PackageManager
import androidx.test.core.app.ApplicationProvider
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.xmlpull.v1.XmlPullParser
import org.xmlpull.v1.XmlPullParserFactory
import java.io.File
import java.io.FileInputStream
import java.util.Locale

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [33], application = android.app.Application::class, packageName = "com.sosmesh.android.wear")
class WearManifestReleaseGateTest {
    @Test
    fun manifest_declaresCompanionNotStandalone() {
        val app = ApplicationProvider.getApplicationContext<android.app.Application>()
        val appInfo = app.packageManager.getApplicationInfo(app.packageName, PackageManager.GET_META_DATA)
        val standalone = appInfo.metaData?.getBoolean("com.google.android.wearable.standalone")
        assertEquals(false, standalone)
    }

    @Test
    fun manifest_hasWatchFeatureAndMinimalPermissions() {
        val app = ApplicationProvider.getApplicationContext<android.app.Application>()
        val flags = PackageManager.GET_CONFIGURATIONS or PackageManager.GET_PERMISSIONS
        val info = app.packageManager.getPackageInfo(app.packageName, flags)
        val reqFeatures = info.reqFeatures?.map { it.name }?.toSet().orEmpty()
        assertTrue(reqFeatures.contains("android.hardware.type.watch"))

        val requested = info.requestedPermissions?.toList().orEmpty()
        val perms = requested.toSet()
        // Robolectric PackageManager reads the merged prodDebug manifest.
        // API 33 omits maxSdkVersion=30 entries (BLUETOOTH, BLUETOOTH_ADMIN).
        val expected =
            setOf(
                Manifest.permission.WAKE_LOCK,
                Manifest.permission.VIBRATE,
                Manifest.permission.INTERNET,
                Manifest.permission.ACCESS_NETWORK_STATE,
                // work-runtime 2.9.0 via core:data / wear-companion
                Manifest.permission.RECEIVE_BOOT_COMPLETED,
                Manifest.permission.BLUETOOTH_SCAN,
                Manifest.permission.BLUETOOTH_CONNECT,
                Manifest.permission.BLUETOOTH_ADVERTISE,
                Manifest.permission.FOREGROUND_SERVICE,
                // not filtered by uses-permission minSdkVersion; declared for API 34+
                Manifest.permission.FOREGROUND_SERVICE_CONNECTED_DEVICE,
                Manifest.permission.POST_NOTIFICATIONS,
                Manifest.permission.ACCESS_FINE_LOCATION,
                Manifest.permission.ACCESS_COARSE_LOCATION,
                // androidx.core:core:1.12.0; name follows the flavor applicationId
                "${BuildConfig.APPLICATION_ID}.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION",
                // known leak via firebase-messaging (core:data); separate decision pending
                "com.google.android.c2dm.permission.RECEIVE",
                // known leak via androidx.test:core (ui-test-junit4 on core:permissions runtime classpath); separate decision pending
                Manifest.permission.REORDER_TASKS,
            )
        if (perms != expected) {
            val extra = (perms - expected).sorted()
            val missing = (expected - perms).sorted()
            val msg = "unexpected wear permissions: extra=$extra missing=$missing"
            System.err.println(msg)
            fail(msg)
        }

        val fineAttrs = usesPermissionAttributes(app, Manifest.permission.ACCESS_FINE_LOCATION)
        val coarseAttrs = usesPermissionAttributes(app, Manifest.permission.ACCESS_COARSE_LOCATION)
        assertNotNull("ACCESS_FINE_LOCATION must be in the merged manifest", fineAttrs)
        assertNotNull("ACCESS_COARSE_LOCATION must be in the merged manifest", coarseAttrs)
        assertFalse(
            "ACCESS_FINE_LOCATION must not carry maxSdkVersion after the wear merge override",
            fineAttrs!!.containsKey("maxSdkVersion"),
        )
        assertFalse(
            "ACCESS_COARSE_LOCATION must not carry maxSdkVersion after the wear merge override",
            coarseAttrs!!.containsKey("maxSdkVersion"),
        )

        val scanAttrs =
            usesPermissionAttributesFromMergedManifestFile(
                Manifest.permission.BLUETOOTH_SCAN,
            )
        assertNotNull(
            "BLUETOOTH_SCAN must be in the merged manifest file",
            scanAttrs,
        )
        val scanFlags =
            (scanAttrs!!["usesPermissionFlags"] ?: scanAttrs["android:usesPermissionFlags"])
                ?.split("|", ",")
                ?.map { it.trim() }
                .orEmpty()
        assertTrue(
            "BLUETOOTH_SCAN must set usesPermissionFlags=neverForLocation in the merged manifest",
            "neverForLocation" in scanFlags,
        )

        assertFalse(perms.contains(Manifest.permission.ACCESS_BACKGROUND_LOCATION))
        assertFalse(perms.contains(Manifest.permission.CAMERA))
        assertFalse(perms.contains(Manifest.permission.RECORD_AUDIO))
        assertFalse(perms.contains(Manifest.permission.CHANGE_NETWORK_STATE))
        assertFalse(perms.contains(Manifest.permission.ACCESS_WIFI_STATE))
        assertFalse(perms.contains(Manifest.permission.CHANGE_WIFI_STATE))
        assertFalse(perms.contains(Manifest.permission.GET_ACCOUNTS))
        assertFalse(perms.contains(Manifest.permission.ACCOUNT_MANAGER))
    }

    private fun usesPermissionAttributes(
        app: android.app.Application,
        permission: String,
    ): Map<String, String>? {
        val parser = app.assets.openXmlResourceParser("AndroidManifest.xml")
        try {
            var event = parser.eventType
            while (event != XmlPullParser.END_DOCUMENT) {
                if (event == XmlPullParser.START_TAG && parser.name == "uses-permission") {
                    val name =
                        parser.getAttributeValue(ANDROID_NS, "name")
                            ?: parser.getAttributeValue(null, "name")
                    if (name == permission) {
                        val attrs = mutableMapOf<String, String>()
                        for (i in 0 until parser.attributeCount) {
                            attrs[parser.getAttributeName(i)] = parser.getAttributeValue(i)
                        }
                        return attrs
                    }
                }
                event = parser.next()
            }
        } finally {
            parser.close()
        }
        return null
    }

    private fun usesPermissionAttributesFromMergedManifestFile(permission: String): Map<String, String>? {
        val file = mergedManifestFile()
        val factory = XmlPullParserFactory.newInstance()
        factory.isNamespaceAware = true
        val parser = factory.newPullParser()
        FileInputStream(file).use { input ->
            parser.setInput(input, Charsets.UTF_8.name())
            var event = parser.eventType
            while (event != XmlPullParser.END_DOCUMENT) {
                if (event == XmlPullParser.START_TAG && parser.name == "uses-permission") {
                    val name =
                        parser.getAttributeValue(ANDROID_NS, "name")
                            ?: parser.getAttributeValue(null, "name")
                    if (name == permission) {
                        val attrs = mutableMapOf<String, String>()
                        for (i in 0 until parser.attributeCount) {
                            attrs[parser.getAttributeName(i)] = parser.getAttributeValue(i)
                        }
                        return attrs
                    }
                }
                event = parser.next()
            }
        }
        return null
    }

    private fun mergedManifestFile(): File {
        val variant =
            BuildConfig.FLAVOR +
                BuildConfig.BUILD_TYPE.replaceFirstChar { ch ->
                    if (ch.isLowerCase()) ch.titlecase(Locale.ROOT) else ch.toString()
                }
        val relative = "build/intermediates/merged_manifest/$variant/AndroidManifest.xml"
        val userDir = File(System.getProperty("user.dir") ?: ".")
        val candidates =
            listOf(
                File(relative),
                File(userDir, relative),
                File(userDir, "wear/$relative"),
                File(userDir, "apps/android/wear/$relative"),
            ).distinctBy { it.canonicalPath }
        val found = candidates.firstOrNull { it.isFile }
        if (found == null) {
            fail(
                "merged wear manifest missing for variant=$variant; looked in " +
                    candidates.joinToString { it.absolutePath },
            )
        }
        return found!!
    }

    private companion object {
        const val ANDROID_NS = "http://schemas.android.com/apk/res/android"
    }
}
