package com.sosmesh.android.wear.ui

import android.content.Context
import com.sosmesh.android.core.ble.BleMeshRadio
import com.sosmesh.android.core.ble.BleRadioStatus
import com.sosmesh.android.core.ble.GattUiConnectionState
import com.sosmesh.android.core.data.sos.SosMessageComposer
import com.sosmesh.android.core.permissions.PermissionFlowCoordinator
import com.sosmesh.android.core.permissions.PermissionStatusReader
import com.sosmesh.android.core.wear.companion.transport.WearCompanionTransport
import com.sosmesh.android.core.wear.companion.watch.WearSosCoordinator
import com.sosmesh.android.meshv2.v2.MeshV2Config
import com.sosmesh.android.meshv2.v2.MeshV2Runtime
import com.sosmesh.android.wear.mesh.WearMeshCoordinator
import com.sosmesh.contracts.CryptoConfig
import com.sosmesh.contracts.transport.EnqueueInput
import com.sosmesh.contracts.transport.OutboxEntryMeta
import com.sosmesh.contracts.transport.OutboxQueueAdapter

internal fun testCryptoConfig(): CryptoConfig =
    CryptoConfig(
        keyId = "dev-test-001",
        serverPublicKey = "BFu/Jxfj3txqvjTtUW7BTYK3iX0E/ysPPwPNk091o1c=",
    )

internal fun testMeshRuntime(): MeshV2Runtime =
    MeshV2Runtime(
        MeshV2Config(
            relayIdHex = "a".repeat(64),
            receiptVerifyPublicKeySpkiBase64 = "",
            isWatch = true,
        ),
    )

internal fun testSosComposer(): SosMessageComposer = SosMessageComposer(testCryptoConfig())

internal fun testPermissionCoordinator(missing: List<String> = emptyList()): PermissionFlowCoordinator =
    PermissionFlowCoordinator(
        sdkInt = 31,
        statusReader =
            object : PermissionStatusReader {
                override fun isGranted(permission: String): Boolean = permission !in missing

                override fun shouldShowRationale(permission: String): Boolean = false
            },
    )

internal fun testWearMeshCoordinator(
    context: Context,
    radio: BleMeshRadio = WearTestBleMeshRadio(),
): WearMeshCoordinator =
    WearMeshCoordinator(
        context = context,
        meshRuntime = testMeshRuntime(),
        bleMeshRadio = radio,
        permissionFlowCoordinator = testPermissionCoordinator(),
    )

internal fun testRelayViewModel(context: Context): WearRelayViewModel =
    WearRelayViewModel(
        context = context,
        coordinator = testWearMeshCoordinator(context),
    )

internal fun testWearSosViewModel(
    coordinator: WearSosCoordinator,
    transport: WearCompanionTransport,
    meshRuntime: MeshV2Runtime = testMeshRuntime(),
    radio: BleMeshRadio = WearTestBleMeshRadio(),
    composer: SosMessageComposer = testSosComposer(),
    outbox: OutboxQueueAdapter = WearTestOutbox(),
): WearSosViewModel =
    WearSosViewModel(
        companionCoordinator = coordinator,
        companionTransport = transport,
        meshRuntime = meshRuntime,
        bleMeshRadio = radio,
        sosComposer = composer,
        outbox = outbox,
    )

internal class WearTestOutbox : OutboxQueueAdapter {
    var enqueueCount = 0
    var lastOrigin: String? = null

    override suspend fun enqueue(
        input: EnqueueInput,
        nowMs: Long,
    ): OutboxEntryMeta {
        enqueueCount++
        lastOrigin = input.origin
        return OutboxEntryMeta(
            sosId = input.sosId,
            digest = input.digest,
            origin = input.origin,
            encryptedBlobBase64 = input.encryptedBlobBase64,
            state = "LOCAL_SAVED",
            retryAtMs = nowMs,
            expiresAtMs = nowMs + 86_400_000L,
            lastError = null,
            createdAtMs = nowMs,
            updatedAtMs = nowMs,
        )
    }

    override suspend fun getByKey(
        sosId: String,
        digest: String,
    ): OutboxEntryMeta? = null

    override suspend fun listAll(): List<OutboxEntryMeta> = emptyList()

    override suspend fun updateState(
        sosId: String,
        digest: String,
        state: String,
        nowMs: Long,
        lastError: String?,
    ): OutboxEntryMeta? = null

    override suspend fun setRetryAt(
        sosId: String,
        digest: String,
        retryAtMs: Long,
        lastError: String?,
    ) = Unit

    override suspend fun setUploadRetryAt(
        sosId: String,
        digest: String,
        retryAtMs: Long,
        lastError: String?,
    ) = Unit

    override suspend fun clearUploadRetry(
        sosId: String,
        digest: String,
    ) = Unit

    override suspend fun countDueForSend(
        nowMs: Long,
        paused: Boolean,
    ): Int = 0

    override suspend fun purgeExpired(nowMs: Long): Int = 0

    override fun close() = Unit
}

internal class WearTestBleMeshRadio : BleMeshRadio {
    var startDiscoveryCount = 0

    override fun startPeerDiscovery(foregroundVisible: Boolean): Result<Unit> {
        startDiscoveryCount++
        return Result.success(Unit)
    }

    override fun stopPeerDiscovery() {}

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
