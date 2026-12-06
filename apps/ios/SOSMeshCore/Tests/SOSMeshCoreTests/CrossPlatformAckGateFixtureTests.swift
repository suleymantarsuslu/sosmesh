import Foundation
import XCTest
@testable import SOSMeshCore

final class CrossPlatformAckGateFixtureTests: XCTestCase {
    func testTransferAckGateFixtureFileExists() throws {
        let url = repoRoot()
            .appendingPathComponent("packages/fixtures/cross-platform/transfer-ack-gate.json")
        XCTAssertTrue(FileManager.default.fileExists(atPath: url.path))
        let data = try Data(contentsOf: url)
        let json = try JSONSerialization.jsonObject(with: data) as? [String: Any]
        let cases = json?["cases"] as? [[String: Any]]
        XCTAssertGreaterThan(cases?.count ?? 0, 0)

        for caseObj in cases ?? [] {
            let caseId = caseObj["id"] as? String ?? "unknown"
            guard let input = caseObj["input"] as? [String: Any],
                  let expect = caseObj["expect"] as? [String: Any] else {
                XCTFail("Fixture case \(caseId) missing input or expect")
                continue
            }
            if let crcValid = input["crcValid"] as? Bool {
                let result = CrossPlatformAckDeliveryGate.evaluateTransfer(
                    CrossPlatformAckTransferInput(
                        crcValid: crcValid,
                        digestValid: input["digestValid"] as? Bool ?? false,
                        chunkAcksComplete: input["chunkAcksComplete"] as? Bool ?? false,
                        transferVerified: input["transferVerified"] as? Bool ?? false
                    )
                )
                XCTAssertEqual(result.mayEmitPeerReceived, expect["mayEmitPeerReceived"] as? Bool)
                XCTAssertEqual(result.mayEmitServerAccepted, expect["mayEmitServerAccepted"] as? Bool)
            }
            if let deliveryState = input["deliveryState"] as? String {
                let state = CrossPlatformAckDeliveryGate.evaluateDeliveryState(deliveryState)
                if let expectedPeer = expect["mayEmitPeerReceived"] as? Bool {
                    XCTAssertEqual(state.mayEmitPeerReceived, expectedPeer)
                }
                if let expectedServer = expect["mayEmitServerAccepted"] as? Bool {
                    XCTAssertEqual(state.mayEmitServerAccepted, expectedServer)
                }
                if let allowed = expect["allowedNextStates"] as? [String] {
                    XCTAssertEqual(state.allowedNextStates, allowed)
                }
                if let forbidden = expect["forbiddenNextStates"] as? [String] {
                    for item in forbidden {
                        XCTAssertTrue(state.forbiddenNextStates.contains(item))
                    }
                }
            }
        }
    }

    func testMutationChunkAckOnlyDiffersFromProductionGate() {
        let input = CrossPlatformAckTransferInput(
            crcValid: true,
            digestValid: true,
            chunkAcksComplete: true,
            transferVerified: false
        )
        XCTAssertFalse(CrossPlatformAckDeliveryGate.evaluateTransfer(input).mayEmitPeerReceived)
        XCTAssertTrue(CrossPlatformAckDeliveryGate.peerReceivedIfIgnoringVerified(input))
    }

    private func repoRoot() -> URL {
        if let envRoot = ProcessInfo.processInfo.environment["SOURCE_ROOT"] {
            let url = URL(fileURLWithPath: envRoot)
            if FileManager.default.fileExists(atPath: url.appendingPathComponent("packages").path) {
                return url
            }
        }
        var url = URL(fileURLWithPath: #filePath)
        for _ in 0 ..< 6 { url.deleteLastPathComponent() }
        return url
    }
}
