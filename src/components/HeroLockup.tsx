import {Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {measureText} from '@remotion/layout-utils';
import {fit, SANS, SCRIPT} from '../fonts';
import type {Hero, Style} from '../timeline';

export const HeroLockup = ({title, theme}: {title: Hero; theme: Style}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const maxWidth = width * (1 - 2 * theme.safe.x) * 0.88;
  const size = fit(title.text, SCRIPT, maxWidth, Math.min(width, height) * (title.size ?? 0.26));
  const column = title.size === undefined ? maxWidth : Math.min(maxWidth,
    measureText({text: title.text, fontFamily: SCRIPT, fontSize: size, validateFontIsLoaded: true}).width + 24);
  const line = (text: string, above: boolean) => text && (
    <span style={{
      fontFamily: SANS, position: 'absolute', whiteSpace: 'nowrap',
      ...(above ? {top: '-0.18em', right: '4%'} : {bottom: '-0.28em', left: '7%'}),
      fontSize: fit(text, SANS, column * 0.46, size * 0.155),
      color: title.dark ? '#101117' : theme.accent,
      opacity: interpolate(frame, [0.07 * fps, 0.25 * fps], [0, 1], {
        extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
      }),
    }}>{text}</span>
  );
  return (
    <div style={{
      width: column, position: 'relative', textAlign: 'center', lineHeight: 1.12,
      color: title.dark ? '#101117' : theme.foreground,
      textShadow: title.dark ? '0 0 12px #fff, 0 0 35px #fffd' : '0 4px 16px #000b',
      opacity: interpolate(frame, [0, fps * 0.13], [0.1, 1], {extrapolateRight: 'clamp'}),
      scale: interpolate(frame, [0, fps * 0.32], [0.92, 1], {
        extrapolateRight: 'clamp', easing: Easing.bezier(0.16, 1, 0.3, 1),
      }),
    }}>
      <span style={{fontFamily: SCRIPT, fontSize: size, whiteSpace: 'nowrap',
        WebkitTextStroke: title.dark ? '3px #fff9eb' : undefined, paintOrder: 'stroke fill'}}>
        {title.text}
      </span>
      {line(title.before, true)}
      {line(title.after, false)}
    </div>
  );
};
