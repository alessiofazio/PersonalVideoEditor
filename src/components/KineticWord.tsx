import {Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {fit, SANS} from '../fonts';
import type {Style} from '../timeline';

type Props = {text: string; theme: Style; caption?: boolean; start?: number; beat?: boolean};

export const KineticWord = ({text, theme, caption = false, start = 0, beat = false}: Props) => {
  const frame = useCurrentFrame() - start;
  const {fps, width, height} = useVideoConfig();
  const reveal = interpolate(frame, [0, fps * (caption ? 0.09 : 0.2)], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.18, 0.8, 0.22, 1),
  });
  const ghost = 1 - reveal;
  const color = beat ? theme.accent : theme.foreground;
  const split = ghost * (caption ? 2 : 5);
  const gradient = !caption && theme.gradient;
  return (
    <span style={{
      display: 'inline-block', fontFamily: SANS, whiteSpace: 'pre', lineHeight: 1.16,
      fontSize: fit(text, SANS, width * (1 - 2 * theme.safe.x) * 0.93,
        Math.min(width, height) * (caption ? theme.caption?.size ?? 0.091 : 0.205)),
      opacity: 1 - ghost * (caption ? 0.4 : 0.92),
      translate: '0 ' + ghost * (caption ? 9 : 22) + 'px',
      filter: 'blur(' + ghost * (caption ? 2 : 6) + 'px) drop-shadow(0 4px 8px #0009)',
      color: gradient ? 'transparent' : color,
      backgroundImage: gradient ? 'linear-gradient(112deg, ' + color + ' 20%, ' + theme.accent + ')' : undefined,
      backgroundClip: gradient ? 'text' : undefined,
      textShadow: ghost > 0 ? split + 'px 0 rgba(255,60,90,' + ghost * 0.52 + '), '
        + (-split) + 'px 0 rgba(40,218,255,' + ghost * 0.5 + ')' : 'none',
    }}>{text}</span>
  );
};
