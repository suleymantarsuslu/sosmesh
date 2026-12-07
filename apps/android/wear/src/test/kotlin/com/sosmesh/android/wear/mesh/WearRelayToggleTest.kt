package com.sosmesh.android.wear.mesh

import android.Manifest
import android.content.Context
import androidx.test.core.app.ApplicationProvider
import com.sosmesh.android.core.ble.BleMeshRadio
import com.sosmesh.android.core.ble.BleRadioStatus
import com.sosmesh.android.core.ble.GattUiConnectionState
import com.sosmesh.android.core.permissions.PermissionFlowCoordinator
import com.sosmesh.android.core.permissions.PermissionStatusReader
import com.sosmesh.android.meshv2.v2.MeshV2Config
import com.sosmesh.android.meshv2.v2.MeshV2Runtime
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [30])
class WearRelayToggleTest {
    @Test
    fun startRelay_enablesNodeAndStartsBle() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val meshRuntime = testMeshRuntime()
        val fakeRadio = FakeBleMeshRadio()
        val permissions = testPermissionCoordinator()

        val coordinator =
            WearMeshCoordinator(
                context = context,
                meshRuntime = meshRuntime,
                bleMeshRadio = fakeRadio,
                permissionFlowCoordinator = permissions,
            )

        assertFalse(coordinator.isRelayActive())
        assertFalse(meshRuntime.node.relayEnabled)

        val result = coordinator.startRelay()

        assertTrue(result.isSuccess)
        assertTrue(coordinator.isRelayActive())
        assertTrue(meshRuntime.node.relayEnabled)
        assertEquals(1, fakeRadio.startDiscoveryCount)
    }

    @Test
    fun stopRelay_disablesNodeAndStopsBle() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val meshRuntime = testMeshRuntime()
        val fakeRadio = FakeBleMeshRadio()
        val permissions = testPermissionCoordinator()

        val coordinator =
            WearMeshCoordinator(
                context = context,
                meshRuntime = meshRuntime,
                bleMeshRadio = fakeRadio,
                permissionFlowCoordinator = permissions,
            )

        coordinator.startRelay()
        assertTrue(coordinator.isRelayActive())

        coordinator.stopRelay()

        assertFalse(coordinator.isRelayActive())
        assertFalse(meshRuntime.node.relayEnabled)
        assertEquals(1, fakeRadio.stopDiscoveryCount)
    }

    @Test
    fun getMissingPermissions_returnsPermissionsFromCoordinator() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val meshRuntime = testMeshRuntime()
        val fakeRadio = FakeBleMeshRadio()
        val permissions =
            testPermissionCoordinator(
                missing =
                    listOf(
                        Manifest.permission.BLUETOOTH_SCAN,
                        Manifest.permission.BLUETOOTH_CONNECT,
                    ),
            )

        val coordinator =
            WearMeshCoordinator(
                context = context,
                meshRuntime = meshRuntime,
                bleMeshRadio = fakeRadio,
                permissionFlowCoordinator = permissions,
            )

        val missing = coordinator.getMissingPermissions()
        assertEquals(2, missing.size)
        assertTrue(missing.contains(Manifest.permission.BLUETOOTH_SCAN))
        assertTrue(missing.contains(Manifest.permission.BLUETOOTH_CONNECT))
    }

    private fun testMeshRuntime(): MeshV2Runtime {
        val runtime =
            MeshV2Runtime(
                MeshV2Config(
                    relayIdHex = "a".repeat(64),
                    receiptVerifyPublicKeySpkiBase64 = "",
                    isWatch = true,
                ),
            )
        // Node defaults to relayEnabled=true; the toggle tests start from a stopped relay.
        runtime.node.relayEnabled = false
        return runtime
    }

    private fun testPermissionCoordinator(missing: List<String> = emptyList()): PermissionFlowCoordinator =
        PermissionFlowCoordinator(
            // API 31+ so the runtime matrix includes the Bluetooth permissions this test names.
            sdkInt = 31,
            statusReader =
                object : PermissionStatusReader {
                    override fun isGranted(permission: String): Boolean = permission !in missing

                    override fun shouldShowRationale(permission: String): Boolean = false
                },
        )

    private class FakeBleMeshRadio : BleMeshRadio {
        var startDiscoveryCount = 0
        var stopDiscoveryCount = 0

        override fun startPeerDiscovery(foregroundVisible: Boolean): Result<Unit> {
            startDiscoveryCount++
            return Result.success(Unit)
        }

        override fun stopPeerDiscovery() {
            stopDiscoveryCount++
        }

        override fun refreshStatus(): BleRadioStatus =
            BleRadioStatus(
                bluetoothEnabled = true,
                permissionsGranted = true,
                locationServicesOk = true,
                scanning = false,
                advertising = false,
                peerCount = 0,
                gattState = GattUiConnectionState.NONE,
                statusMessage = "test",
            )

        override fun connectFirstDiscoveredPeer(): Result<Unit> = Result.success(Unit)

        override fun connectBestPeer(exclude: Set<String>): Result<String> = Result.success("test")

        override fun connectedPeerId(): String? = null

        override fun peerHops(): Map<String, Int> = emptyMap()

        override fun disconnectPeerSession() {}

        override fun tickGattReconnect(): Result<Unit>? = null
    }
}
