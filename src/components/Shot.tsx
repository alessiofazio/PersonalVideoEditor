import {chromaticAberration} from '@remotion/effects/chromatic-aberration';
import {colorCorrection} from '@remotion/effects/color-correction';
import {invert} from '@remotion/effects/invert';
import {vignette} from '@remotion/effects/vignette';
import {Video} from '@remotion/media';
import {AbsoluteFill, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Clip} from '../timeline';
import {FlashCut} from './FlashCut';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const coolGrade = colorCorrection({
  exposure: -0.12, temperature: -0.22, tint: 0.04, blacks: -0.04,
  shadows: -0.11, highlights: -0.13, contrast: 1.12, saturation: 0.92,
});
const edgeShade = vignette({amount: 0.34, radius: 0.57, feather: 0.4});

export const Shot = ({clip}: {clip: Clip}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const {look} = clip;
  const fade = clip.transition === 'fade'
    ? interpolate(frame, [0, Math.min(clip.durationInFrames, fps * 0.23)], [0, 1], clamp)
    : 1;
  const hit = interpolate(frame, [0, fps * 0.19], [1, 0], clamp);
  const scale = look?.motion === 'pulse'
    ? interpolate(frame, [0, fps * 0.26], [1.12, 1.025], {...clamp, easing: Easing.out(Easing.cubic)})
    : look?.motion === 'push'
      ? interpolate(frame, [0, clip.durationInFrames], [1.01, 1.085], clamp) : 1;
  const effects = look ? [
    coolGrade,
    edgeShade,
    ...(look.impact === 'rgb' && hit > 0
      ? [chromaticAberration({amount: width * 0.012 * hit, angle: -12})] : []),
    ...(look.impact === 'negative' && frame === 0 ? [invert({amount: 1})] : []),
  ] : undefined;
  const matte = look?.matte ?? 0;
  const light = look?.lighting === 'red-blue'
    ? 'radial-gradient(ellipse at 2% 40%, #ff2038 0%, #ba10266b 29%, transparent 57%), ' +
      'radial-gradient(ellipse at 94% 63%, #115bff 0%, #0620af70 26%, transparent 55%)'
    : 'radial-gradient(ellipse at 92% 23%, #0088f6 0%, #0840ac65 28%, transparent 56%)';
  return (
    <>
      <AbsoluteFill style={{overflow: 'hidden', isolation: 'isolate', opacity: fade}}>
        <Video src={staticFile(clip.src)} trimBefore={clip.trimBefore} volume={clip.volume}
          effects={effects} style={{width: '100%', height: '100%', scale}} />
        {look && look.lighting !== 'cool' && (
          <div style={{
            position: 'absolute', inset: `${100 * matte}% 0`, backgroundImage: light,
            mixBlendMode: 'screen', opacity: 0.28 + hit * 0.26,
          }} />
        )}
        {matte > 0 && (
          <>
            <div style={{position: 'absolute', inset: '0 0 auto', height: `${100 * matte}%`, background: '#000'}} />
            <div style={{position: 'absolute', inset: 'auto 0 0', height: `${100 * matte}%`, background: '#000'}} />
          </>
        )}
      </AbsoluteFill>
      {clip.flash && <FlashCut />}
    </>
  );
};
