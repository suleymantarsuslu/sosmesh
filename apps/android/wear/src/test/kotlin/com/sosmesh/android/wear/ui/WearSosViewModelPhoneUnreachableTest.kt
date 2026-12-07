package com.sosmesh.android.wear.ui

import com.sosmesh.android.core.wear.companion.queue.InMemoryWearOfflineQueueStore
import com.sosmesh.android.core.wear.companion.transport.WearCompanionTransport
import com.sosmesh.android.core.wear.companion.watch.WearSosCoordinator
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.delay
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import kotlinx.coroutines.withTimeout
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class WearSosViewModelPhoneUnreachableTest {
    @Before
    fun setUp() {
        Dispatchers.setMain(UnconfinedTestDispatcher())
    }

    @After
    fun tearDown() {
        Dispatchers.resetMain()
    }

    @Test
    fun whenPhoneUnreachable_sendsViaMesh_showsCorrectStatus() =
        runBlocking {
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
            // runTest virtual time would expire this wait before Dispatchers.IO finishes.
            withTimeout(5_000) {
                while (
                    fakeOutbox.enqueueCount < 1 ||
                    fakeOutbox.lastOrigin == null ||
                    fakeRadio.startDiscoveryCount < 1
                ) {
                    delay(10)
                }
            }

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
