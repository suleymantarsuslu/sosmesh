package com.sosmesh.android.feature.sos

import android.util.Log
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.sosmesh.android.core.data.mesh.SosPeerDeliveryKickResult
import com.sosmesh.android.core.data.mesh.SosPeerDeliveryPort
import com.sosmesh.android.core.data.sos.DraftInvalidReason
import com.sosmesh.android.core.data.sos.LocationSnapshot
import com.sosmesh.android.core.data.sos.SosComposeRequest
import com.sosmesh.android.core.data.sos.SosDraftInput
import com.sosmesh.android.core.data.sos.SosDraftValidation
import com.sosmesh.android.core.data.sos.SosDraftValidator
import com.sosmesh.android.core.model.SosType
import com.sosmesh.android.feature.sos.location.SosLocationProvider
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.util.Locale
import javax.inject.Inject

enum class SosWizardStep {
    FORM,
    PREVIEW,
    DONE,
    FOLLOWUP,
}

enum class SosPeerDeliveryHint {
    NONE,
    TRANSFER_STARTED,
    WAITING_FOR_PEER,
    PERMISSIONS_REQUIRED,
    BLOCKED,
}

data class SosFormUiState(
    val step: SosWizardStep = SosWizardStep.FORM,
    val selectedType: SosType = SosType.DEPREM,
    val personCountText: String = "1",
    val personCountUnknown: Boolean = false,
    val note: String = "",
    val useManualLocation: Boolean = false,
    val manualLat: String = "",
    val manualLng: String = "",
    val gpsLocation: LocationSnapshot = LocationSnapshot.unknown(),
    val validationError: DraftInvalidReason? = null,
    val canContinue: Boolean = true,
    val savedMessageId: String? = null,
    val offlineMode: Boolean = true,
    val peerDeliveryHint: SosPeerDeliveryHint = SosPeerDeliveryHint.NONE,
    val photoUri: android.net.Uri? = null,
    val voiceFile: java.io.File? = null,
    val voiceDuration: Int = 0,
    val isRecording: Boolean = false,
    val uploadToken: String? = null,
    val showConfirmationDialog: Boolean = false,
    val showDeliveredDialog: Boolean = false,
    val hasOpenCase: Boolean = false,
    val openCaseSosId: String? = null,
    /** mesh-v2 §8.1: SOS accepted but held until the rate window opens ("Queued, will be sent"). */
    val queuedUntilMs: Long? = null,
)

@HiltViewModel
class SosFormViewModel
    @Inject
    constructor(
        private val locationProvider: SosLocationProvider,
        private val submitRepository: SosSubmitRepository,
        private val peerDelivery: SosPeerDeliveryPort,
        private val bleMeshReadiness: com.sosmesh.android.core.permissions.BleMeshReadiness,
        private val permissionFlowCoordinator: com.sosmesh.android.core.permissions.PermissionFlowCoordinator,
        private val pendingStore: com.sosmesh.android.feature.sos.attachment.AttachmentPendingStore,
        private val notificationManager: com.sosmesh.android.feature.sos.notification.SosDeliveryNotificationManager,
        private val openCaseTracker: OpenCaseTracker,
    ) : ViewModel() {
        private val _uiState = MutableStateFlow(SosFormUiState())
        val uiState: StateFlow<SosFormUiState> = _uiState.asStateFlow()

        init {
            refreshLocation()
            checkOpenCase()
            pollForDeliveryDialog()
        }

        fun refreshLocation() {
            val initialLoc = locationProvider.currentLocation()
            _uiState.update { it.copy(gpsLocation = initialLoc) }
            revalidate()

            if (locationProvider is com.sosmesh.android.feature.sos.location.AndroidGpsLocationProvider) {
                viewModelScope.launch {
                    val freshLoc = locationProvider.requestLocationAsync()
                    if (freshLoc.source == com.sosmesh.android.core.data.sos.LocationSource.GPS) {
                        _uiState.update { it.copy(gpsLocation = freshLoc) }
                        revalidate()
                    }
                }
            }
        }

        fun selectType(type: SosType) {
            _uiState.update { it.copy(selectedType = type) }
        }

        fun setPersonCountText(value: String) {
            _uiState.update { it.copy(personCountText = value, personCountUnknown = false) }
            revalidate()
        }

        fun setPersonCountUnknown(unknown: Boolean) {
            _uiState.update {
                it.copy(
                    personCountUnknown = unknown,
                    personCountText = if (unknown) "" else it.personCountText,
                )
            }
            revalidate()
        }

        fun setNote(value: String) {
            _uiState.update { it.copy(note = value) }
            revalidate()
        }

        fun setUseManualLocation(enabled: Boolean) {
            _uiState.update { it.copy(useManualLocation = enabled) }
        }

        fun setManualLat(value: String) {
            _uiState.update { it.copy(manualLat = value) }
        }

        fun setManualLng(value: String) {
            _uiState.update { it.copy(manualLng = value) }
        }

        fun setPhotoUri(uri: android.net.Uri?) {
            _uiState.update { it.copy(photoUri = uri) }
        }

        fun setVoiceFile(
            file: java.io.File?,
            duration: Int = 0,
        ) {
            _uiState.update { it.copy(voiceFile = file, voiceDuration = duration) }
        }

        fun setRecording(isRecording: Boolean) {
            _uiState.update { it.copy(isRecording = isRecording) }
        }

        fun goToPreview() {
            if (!revalidate()) return
            _uiState.update { it.copy(step = SosWizardStep.PREVIEW, validationError = null) }
        }

        fun backFromPreview() {
            _uiState.update { it.copy(step = SosWizardStep.FORM) }
        }

        private val rateLimiter = com.sosmesh.android.meshv2.v2.SosRateLimiter()
        private var lastOwnMessageId: String? = null
        private var lastOwnDigest: String? = null
        private var lastOwnLeftDevice: Boolean = false

        fun confirmAndSave(nowMs: Long = System.currentTimeMillis()) {
            if (!revalidate()) return
            // mesh-v2 §8.1: never refuse. Replace an unsent previous SOS (new messageId) or queue until the window opens.
            val decision = rateLimiter.decide(nowMs, lastOwnMessageId, lastOwnLeftDevice)
            viewModelScope.launch {
                val replaced =
                    (decision as? com.sosmesh.android.meshv2.v2.SosRateLimiter.Decision.ReplacePrevious)?.let { r ->
                        lastOwnDigest?.let { d -> r.previousMessageId to d }
                    }
                if (decision is com.sosmesh.android.meshv2.v2.SosRateLimiter.Decision.Queue) {
                    _uiState.update { it.copy(queuedUntilMs = decision.releaseAtMs) }
                }
                runCatching {
                    performSaveAfterPreview(
                        nowMs,
                        queuedRetryAt = (decision as? com.sosmesh.android.meshv2.v2.SosRateLimiter.Decision.Queue)?.releaseAtMs,
                    )
                    replaced?.let { (id, digest) -> submitRepository.deleteIfUnsent(id, digest) }
                    if (decision is com.sosmesh.android.meshv2.v2.SosRateLimiter.Decision.Queue) {
                        rateLimiter.recordRelease(decision.releaseAtMs)
                        _uiState.update { it.copy(queuedUntilMs = null) }
                    }
                }
                    .onFailure { throwable ->
                        if (throwable is CancellationException) throw throwable
                        Log.e("SosFormViewModel", "sos_save_failed", throwable)
                    }
            }
        }

        internal suspend fun performSaveAfterPreview(
            nowMs: Long,
            queuedRetryAt: Long? = null,
        ) {
            val state = _uiState.value
            val location = resolvedLocation(state)
            val personCount = SosDraftValidator.parsedPersonCount(state.toDraftInput())
            val language = Locale.getDefault().language
            val composed =
                submitRepository.submit(
                    SosComposeRequest(
                        sosType = state.selectedType,
                        personCount = personCount,
                        note = state.note,
                        location = location,
                        languageTag = language,
                        nowMs = nowMs,
                    ),
                    queuedRetryAt = queuedRetryAt,
                )

            state.photoUri?.let { uri ->
                val file = java.io.File(uri.path ?: return@let)
                if (file.exists()) {
                    pendingStore.add(
                        com.sosmesh.android.feature.sos.attachment.PendingAttachment(
                            sosId = composed.message.id,
                            kind = "image",
                            filePath = file.absolutePath,
                            mimeType = "image/jpeg",
                        ),
                    )
                }
            }
            state.voiceFile?.let { file ->
                if (file.exists()) {
                    pendingStore.add(
                        com.sosmesh.android.feature.sos.attachment.PendingAttachment(
                            sosId = composed.message.id,
                            kind = "audio",
                            filePath = file.absolutePath,
                            mimeType = "audio/aac",
                        ),
                    )
                }
            }

            val delivery =
                runCatching {
                    if (bleMeshReadiness.canRunBleMeshFeatures()) {
                        peerDelivery.kickOffAfterLocalSave(nowMs, foregroundVisible = true)
                    } else {
                        SosPeerDeliveryKickResult.PermissionsMissing(permissionFlowCoordinator.missingPermissions())
                    }
                }.getOrElse { error ->
                    if (error is CancellationException) throw error
                    SosPeerDeliveryKickResult.Blocked(error.message ?: "peer_kickoff_failed")
                }
            notificationManager.trackPendingSos(composed.message.id)
            lastOwnMessageId = composed.message.id
            lastOwnDigest = composed.digest
            lastOwnLeftDevice = delivery is SosPeerDeliveryKickResult.TransferStarted

            openCaseTracker.markCaseOpen(composed.message.id, nowMs)

            _uiState.update {
                it.copy(
                    step = SosWizardStep.DONE,
                    savedMessageId = composed.message.id,
                    peerDeliveryHint = delivery.toHint(),
                    showConfirmationDialog = true,
                    hasOpenCase = true,
                    openCaseSosId = composed.message.id,
                )
            }
        }

        fun dismissConfirmationDialog() {
            _uiState.update { it.copy(showConfirmationDialog = false) }
        }

        fun dismissDeliveredDialog() {
            val sosId = _uiState.value.savedMessageId
            if (sosId != null) {
                notificationManager.markDeliveryDialogShown(sosId)
            }
            _uiState.update { it.copy(showDeliveredDialog = false) }
        }

        fun checkOpenCase() {
            val nowMs = System.currentTimeMillis()
            val hasOpen = openCaseTracker.hasOpenCase(nowMs)
            val openSosId = openCaseTracker.getOpenCaseSosId()
            _uiState.update {
                it.copy(
                    hasOpenCase = hasOpen,
                    openCaseSosId = openSosId,
                    step = if (hasOpen) SosWizardStep.FOLLOWUP else SosWizardStep.FORM,
                )
            }
        }

        private fun pollForDeliveryDialog() {
            viewModelScope.launch {
                while (true) {
                    kotlinx.coroutines.delay(1000L)
                    val pendingDialog = notificationManager.getPendingDeliveryDialog()
                    if (pendingDialog != null) {
                        _uiState.update { it.copy(showDeliveredDialog = true, savedMessageId = pendingDialog) }
                        break
                    }
                }
            }
        }

        fun resetFlow() {
            _uiState.update { it.copy(showConfirmationDialog = false) }
            _uiState.value = SosFormUiState()
            refreshLocation()
            checkOpenCase()
        }

        fun effectiveLocation(state: SosFormUiState = _uiState.value): LocationSnapshot = resolvedLocation(state)

        private fun resolvedLocation(state: SosFormUiState): LocationSnapshot {
            if (state.useManualLocation) {
                val lat = state.manualLat.trim().toDoubleOrNull()
                val lng = state.manualLng.trim().toDoubleOrNull()
                if (lat != null && lng != null && lat in -90.0..90.0 && lng in -180.0..180.0) {
                    return LocationSnapshot.manual(lat, lng)
                }
            }
            return state.gpsLocation
        }

        private fun revalidate(): Boolean {
            val state = _uiState.value
            when (val result = SosDraftValidator.validate(state.toDraftInput())) {
                is SosDraftValidation.Valid -> {
                    _uiState.update { it.copy(validationError = null, canContinue = true) }
                    return true
                }
                is SosDraftValidation.Invalid -> {
                    _uiState.update {
                        it.copy(validationError = result.reason, canContinue = false)
                    }
                    return false
                }
            }
        }

        private fun SosFormUiState.toDraftInput(): SosDraftInput =
            SosDraftInput(
                sosType = selectedType,
                personCountText = personCountText,
                personCountUnknown = personCountUnknown,
                note = note,
            )

        private fun SosPeerDeliveryKickResult.toHint(): SosPeerDeliveryHint =
            when (this) {
                SosPeerDeliveryKickResult.Idle,
                SosPeerDeliveryKickResult.SenderBusy,
                SosPeerDeliveryKickResult.TransferStarted,
                -> SosPeerDeliveryHint.TRANSFER_STARTED
                SosPeerDeliveryKickResult.WaitingForGatt -> SosPeerDeliveryHint.WAITING_FOR_PEER
                is SosPeerDeliveryKickResult.PermissionsMissing -> SosPeerDeliveryHint.PERMISSIONS_REQUIRED
                is SosPeerDeliveryKickResult.Blocked -> SosPeerDeliveryHint.BLOCKED
            }
    }
