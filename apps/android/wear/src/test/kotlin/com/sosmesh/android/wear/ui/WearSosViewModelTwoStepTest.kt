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
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class WearSosViewModelTwoStepTest {
    private val store = InMemoryWearOfflineQueueStore()
    private val transport = RecordingWearTransport(reachable = true)
    private val coordinator = WearSosCoordinator(store, transport)
    private lateinit var viewModel: WearSosViewModel

    @Before
    fun setUp() {
        Dispatchers.setMain(UnconfinedTestDispatcher())
        viewModel = testWearSosViewModel(coordinator, transport)
    }

    @After
    fun tearDown() {
        Dispatchers.resetMain()
    }

    @Test
    fun pressAndRelease_opensConfirm_withoutEnqueue() {
        viewModel.onSosPressStart()
        viewModel.onSosPressRelease()
        assertEquals(WearConfirmStep.CONFIRM_DIALOG, viewModel.confirmStep)
        assertNull(coordinator.latestEntry())
        assertEquals(0, transport.sendAttempts)
    }

    @Test
    fun cancel_afterConfirmDialog_doesNotEnqueue() {
        viewModel.onSosPressStart()
        viewModel.onSosPressRelease()
        viewModel.onConfirmCancel()
        assertEquals(WearConfirmStep.CANCELLED, viewModel.confirmStep)
        assertNull(coordinator.latestEntry())
        assertEquals(0, transport.sendAttempts)
    }

    @Test
    fun cancelAcknowledged_returnsToIdle() {
        viewModel.onSosPressStart()
        viewModel.onSosPressRelease()
        viewModel.onConfirmCancel()
        viewModel.onCancelAcknowledged()
        assertEquals(WearConfirmStep.IDLE, viewModel.confirmStep)
        assertNull(coordinator.latestEntry())
    }

    @Test
    fun confirmSend_enqueuesOnce() =
        runBlocking {
            viewModel.onSosPressStart()
            viewModel.onSosPressRelease()
            viewModel.onConfirmSend(nowMs = 42L)
            // onConfirmSend continues on Dispatchers.IO; wait in real time (not runTest virtual time).
            withTimeout(5_000) {
                while (coordinator.latestEntry() == null) {
                    delay(10)
                }
            }
            assertEquals(WearConfirmStep.IDLE, viewModel.confirmStep)
            assertNotNull(coordinator.latestEntry())
            assertEquals(1, store.listAll().size)
        }

    @Test
    fun shortTapOnly_armedButNoDialogIfReleaseWithoutFullPress() {
        viewModel.onSosPressStart()
        assertEquals(WearConfirmStep.FIRST_ARMED, viewModel.confirmStep)
        assertNull(coordinator.latestEntry())
    }

    private class RecordingWearTransport(
        private val reachable: Boolean,
    ) : WearCompanionTransport {
        var sendAttempts: Int = 0

        override fun isPhoneReachable(): Boolean = reachable

        override fun sendCreateToPhone(
            payload: ByteArray,
            onSuccess: () -> Unit,
            onFailure: (String) -> Unit,
        ) {
            sendAttempts += 1
            if (reachable) {
                onSuccess()
            } else {
                onFailure("phone_not_reachable")
            }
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
