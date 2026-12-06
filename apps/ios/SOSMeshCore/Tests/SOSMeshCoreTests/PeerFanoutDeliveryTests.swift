import XCTest
@testable import SOSMeshCore

final class PeerFanoutDeliveryTests: XCTestCase {
    func testFanout_threePeers_oneFailure_otherTwoReceive() async {
        let store = PeerDeliveryRecordStore()
        let sosId = "sos-1"

        let allPeers: Set<String> = ["peer-a", "peer-b", "peer-c"]

        let beforeAny = await store.hasDeliveredToAll(sosId: sosId, allDiscoveredPeerIds: allPeers)
        XCTAssertFalse(beforeAny)

        await store.recordDelivery(sosId: sosId, peerId: "peer-a")
        let afterA = await store.hasDeliveredToAll(sosId: sosId, allDiscoveredPeerIds: allPeers)
        let peersAfterA = await store.getDeliveredPeers(sosId: sosId)
        XCTAssertFalse(afterA)
        XCTAssertEqual(peersAfterA, ["peer-a"])

        await store.recordDelivery(sosId: sosId, peerId: "peer-c")
        let afterAC = await store.hasDeliveredToAll(sosId: sosId, allDiscoveredPeerIds: allPeers)
        let peersAfterAC = await store.getDeliveredPeers(sosId: sosId)
        XCTAssertFalse(afterAC)
        XCTAssertEqual(peersAfterAC, ["peer-a", "peer-c"])

        await store.recordDelivery(sosId: sosId, peerId: "peer-b")
        let afterAll = await store.hasDeliveredToAll(sosId: sosId, allDiscoveredPeerIds: allPeers)
        let peersAfterAll = await store.getDeliveredPeers(sosId: sosId)
        XCTAssertTrue(afterAll)
        XCTAssertEqual(peersAfterAll, ["peer-a", "peer-b", "peer-c"])
    }

    func testFanout_emptyPeerSet_consideredComplete() async {
        let store = PeerDeliveryRecordStore()
        let sosId = "sos-empty"

        let complete = await store.hasDeliveredToAll(sosId: sosId, allDiscoveredPeerIds: [])
        XCTAssertTrue(complete)
    }

    func testFanout_newPeerDiscovered_fanoutContinues() async {
        let store = PeerDeliveryRecordStore()
        let sosId = "sos-2"

        let initialPeers: Set<String> = ["peer-a", "peer-b"]
        await store.recordDelivery(sosId: sosId, peerId: "peer-a")
        await store.recordDelivery(sosId: sosId, peerId: "peer-b")

        let initialComplete = await store.hasDeliveredToAll(sosId: sosId, allDiscoveredPeerIds: initialPeers)
        XCTAssertTrue(initialComplete)

        let extendedPeers: Set<String> = ["peer-a", "peer-b", "peer-c"]
        let extendedIncomplete = await store.hasDeliveredToAll(sosId: sosId, allDiscoveredPeerIds: extendedPeers)
        XCTAssertFalse(extendedIncomplete)

        await store.recordDelivery(sosId: sosId, peerId: "peer-c")
        let extendedComplete = await store.hasDeliveredToAll(sosId: sosId, allDiscoveredPeerIds: extendedPeers)
        XCTAssertTrue(extendedComplete)
    }

    func testFanout_multipleMessages_trackedIndependently() async {
        let store = PeerDeliveryRecordStore()
        let sos1 = "sos-1"
        let sos2 = "sos-2"
        let allPeers: Set<String> = ["peer-a", "peer-b"]

        await store.recordDelivery(sosId: sos1, peerId: "peer-a")
        await store.recordDelivery(sosId: sos2, peerId: "peer-a")
        await store.recordDelivery(sosId: sos2, peerId: "peer-b")

        let sos1Incomplete = await store.hasDeliveredToAll(sosId: sos1, allDiscoveredPeerIds: allPeers)
        let sos2Complete = await store.hasDeliveredToAll(sosId: sos2, allDiscoveredPeerIds: allPeers)
        XCTAssertFalse(sos1Incomplete)
        XCTAssertTrue(sos2Complete)

        await store.recordDelivery(sosId: sos1, peerId: "peer-b")
        let sos1Complete = await store.hasDeliveredToAll(sosId: sos1, allDiscoveredPeerIds: allPeers)
        XCTAssertTrue(sos1Complete)
    }

    func testFanout_clearRecords_resetsState() async {
        let store = PeerDeliveryRecordStore()
        let sosId = "sos-clear"
        let allPeers: Set<String> = ["peer-a", "peer-b"]

        await store.recordDelivery(sosId: sosId, peerId: "peer-a")
        await store.recordDelivery(sosId: sosId, peerId: "peer-b")
        let beforeClear = await store.hasDeliveredToAll(sosId: sosId, allDiscoveredPeerIds: allPeers)
        XCTAssertTrue(beforeClear)

        await store.clearMessageRecords(sosId: sosId)
        let peersAfterClear = await store.getDeliveredPeers(sosId: sosId)
        let afterClear = await store.hasDeliveredToAll(sosId: sosId, allDiscoveredPeerIds: allPeers)
        XCTAssertEqual(peersAfterClear, [])
        XCTAssertFalse(afterClear)
    }

    func testFanout_duplicateDelivery_idempotent() async {
        let store = PeerDeliveryRecordStore()
        let sosId = "sos-dup"

        await store.recordDelivery(sosId: sosId, peerId: "peer-a")
        await store.recordDelivery(sosId: sosId, peerId: "peer-a")
        await store.recordDelivery(sosId: sosId, peerId: "peer-a")

        let peers = await store.getDeliveredPeers(sosId: sosId)
        XCTAssertEqual(peers, ["peer-a"])
    }
}
