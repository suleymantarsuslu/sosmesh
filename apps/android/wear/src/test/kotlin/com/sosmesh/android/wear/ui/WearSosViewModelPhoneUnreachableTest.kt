package com.sosmesh.android.wear.ui

import com.sosmesh.android.core.wear.companion.queue.InMemoryWearOfflineQueueStore
import com.sosmesh.android.core.wear.companion.transport.WearCompanionTransport
import com.sosmesh.android.core.wear.companion.watch.WearSosCoordinator
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class WearSosViewModelPhoneUnreachableTest {
    private val testDispatcher = StandardTestDispatcher()

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
    }

    @Test
    fun whenPhoneUnreachable_sendsViaMesh_showsCorrectStatus() = runTest {
        val store = InMemoryWearOfflineQueueStore()
        val transport = UnreachableTransport()
        val coordinator = WearSosCoordinator(store, transport)
        val fakeOutbox = WearTestOutbox()
        val fakeRadio = WearTestBleMeshRadio()

        val viewModel =
            testWearSosViewModel(
                coordinator = coordinator,
                transport = transport,
                radio = fakeRadio,
                outbox = fakeOutbox,
            )

        viewModel.onSosPressStart()
        viewModel.onSosPressRelease()
        viewModel.onConfirmSend(nowMs = 100L)
        advanceUntilIdle()

        viewModel.refreshStatus(nowMs = 101L)

        assertEquals(1, fakeOutbox.enqueueCount)
        assertEquals("wear_mesh", fakeOutbox.lastOrigin)
        assertEquals(1, fakeRadio.startDiscoveryCount)
        assertFalse(viewModel.showsFalseSuccess)
    }

    private class UnreachableTransport : WearCompanionTransport {
        override fun isPhoneReachable(): Boolean = false

        override fun sendCreateToPhone(
            payload: ByteArray,
            onSuccess: () -> Unit,
            onFailure: (String) -> Unit,
        ) {
            onFailure("phone_not_reachable")
        }

        override fun sendCreateToNode(
            nodeId: String,
            payload: ByteArray,
            onSuccess: () -> Unit,
            onFailure: (String) -> Unit,
        ) {
            sendCreateToPhone(payload, onSuccess, onFailure)
        }
    }
}
