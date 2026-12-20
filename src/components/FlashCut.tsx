import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

export const FlashCut = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (frame >= fps * 0.13) return null;
  return <AbsoluteFill style={{
    backgroundColor: '#fffaf1',
    opacity: interpolate(frame, [0, fps * 0.04, fps * 0.13], [0.8, 0.36, 0]),
  }} />;
};
