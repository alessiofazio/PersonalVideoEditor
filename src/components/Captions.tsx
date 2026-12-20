import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Timeline} from '../timeline';
import {KineticWord} from './KineticWord';

// Ricerca sulla griglia globale. Evita migliaia di Sequence per interviste lunghe.
export const Captions = ({captions, style, beatFrames}: Pick<Timeline, 'captions' | 'style' | 'beatFrames'>) => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const now = Math.round(frame * 1000 / fps);
  let lo = 0;
  let hi = captions.length;
  while (lo < hi) {
    const mid = (lo + hi) >>> 1;
    if (captions[mid].endMs <= now) lo = mid + 1;
    else hi = mid;
  }
  const word = captions[lo];
  if (!word || now < word.startMs) return null;
  const start = Math.round(word.startMs * fps / 1000);
  return (
    <AbsoluteFill style={style.caption ? {alignItems: 'center',
      height: 0, top: height * style.caption.y, justifyContent: 'center'} : {
      alignItems: 'center', justifyContent: 'flex-end',
      paddingBottom: height * style.safe.bottom + 12}}>
      <KineticWord caption text={word.text.trim()} theme={style} start={start}
        beat={beatFrames.some(b => Math.abs(b - start) <= 1)} />
    </AbsoluteFill>
  );
};
