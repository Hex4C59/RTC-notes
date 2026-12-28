// This file is inserted inside namespace webrtc in the pinned integration test.
// The official fixture supplies threads, factories, test sources and fake signaling.
TEST_P(PeerConnectionIntegrationTest, StudyVideoOnlyOneWay) {
  ASSERT_TRUE(CreatePeerConnectionWrappers());
  ConnectFakeSignaling();
  caller()->AddVideoTrack();
  caller()->CreateAndSetAndSignalOffer();
  ASSERT_TRUE(WaitUntil([&] { return SignalingStateStable(); }));
  MediaExpectations expected;
  expected.CalleeExpectsSomeVideo();
  expected.CalleeExpectsNoAudio();
  expected.CallerExpectsNoAudio();
  expected.CallerExpectsNoVideo();
  ASSERT_TRUE(ExpectNewFrames(expected));
  RTC_LOG(LS_INFO) << "[study-one-way] callee video="
                  << callee()->min_video_frames_received_per_track()
                  << ", caller video=" << caller()->min_video_frames_received_per_track();
  caller()->pc()->Close();
  callee()->pc()->Close();
  EXPECT_EQ(PeerConnectionInterface::kClosed, caller()->pc()->signaling_state());
  EXPECT_EQ(PeerConnectionInterface::kClosed, callee()->pc()->signaling_state());
}

TEST_P(PeerConnectionIntegrationTest, StudyVideoOnlyTwoWay) {
  ASSERT_TRUE(CreatePeerConnectionWrappers());
  ConnectFakeSignaling();
  caller()->AddVideoTrack();
  callee()->AddVideoTrack();
  caller()->CreateAndSetAndSignalOffer();
  ASSERT_TRUE(WaitUntil([&] { return SignalingStateStable(); }));
  MediaExpectations expected;
  expected.ExpectBidirectionalVideo();
  expected.ExpectNoAudio();
  ASSERT_TRUE(ExpectNewFrames(expected));
  RTC_LOG(LS_INFO) << "[study-two-way] caller video="
                  << caller()->min_video_frames_received_per_track()
                  << ", callee video=" << callee()->min_video_frames_received_per_track();
  caller()->pc()->Close();
  callee()->pc()->Close();
  EXPECT_EQ(PeerConnectionInterface::kClosed, caller()->pc()->signaling_state());
  EXPECT_EQ(PeerConnectionInterface::kClosed, callee()->pc()->signaling_state());
}
