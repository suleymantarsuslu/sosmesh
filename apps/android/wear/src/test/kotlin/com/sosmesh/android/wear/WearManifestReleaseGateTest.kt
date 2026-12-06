package com.sosmesh.android.wear

import android.Manifest
import android.content.pm.PackageInfo
import android.content.pm.PackageManager
import androidx.test.core.app.ApplicationProvider
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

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
        // Exact set declared by the wear manifest. PackageManager lists all
        // uses-permission names, including those with maxSdkVersion (BLUETOOTH/ADMIN)
        // and those with a non-filtering minSdkVersion (FGS connected-device).
        val expected =
            setOf(
                Manifest.permission.WAKE_LOCK,
                Manifest.permission.VIBRATE,
                Manifest.permission.INTERNET,
                Manifest.permission.ACCESS_NETWORK_STATE,
                Manifest.permission.BLUETOOTH_SCAN,
                Manifest.permission.BLUETOOTH_CONNECT,
                Manifest.permission.BLUETOOTH_ADVERTISE,
                Manifest.permission.FOREGROUND_SERVICE,
                Manifest.permission.FOREGROUND_SERVICE_CONNECTED_DEVICE,
                Manifest.permission.POST_NOTIFICATIONS,
                Manifest.permission.ACCESS_FINE_LOCATION,
                Manifest.permission.ACCESS_COARSE_LOCATION,
                Manifest.permission.BLUETOOTH,
                Manifest.permission.BLUETOOTH_ADMIN,
            )
        assertEquals(
            "unexpected wear permissions: extra=${perms - expected} missing=${expected - perms}",
            expected,
            perms,
        )

        val scanIndex = requested.indexOf(Manifest.permission.BLUETOOTH_SCAN)
        assertTrue("BLUETOOTH_SCAN must be declared", scanIndex >= 0)
        val permissionFlags = requireNotNull(info.requestedPermissionsFlags) {
            "requestedPermissionsFlags missing"
        }
        assertTrue(
            "BLUETOOTH_SCAN must set usesPermissionFlags=neverForLocation",
            (permissionFlags[scanIndex] and PackageInfo.REQUESTED_PERMISSION_NEVER_FOR_LOCATION) != 0,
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
}
