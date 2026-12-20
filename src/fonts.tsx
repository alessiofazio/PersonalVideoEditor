import {loadFont} from '@remotion/fonts';
import {fitText} from '@remotion/layout-utils';
import {useEffect, useState, type ReactNode} from 'react';
import {staticFile, useDelayRender} from 'remotion';
import type {Timeline} from './timeline';

export const SANS = 'EditorSans';
export const SCRIPT = 'EditorScript';

export const fit = (text: string, family: string, width: number, cap: number) =>
  text.trim() ? Math.min(cap, fitText({text, fontFamily: family, withinWidth: width,
    validateFontIsLoaded: true}).fontSize) : cap;

export const LocalFonts = ({timeline, children}: {timeline: Timeline; children: ReactNode}) => {
  const {delayRender, continueRender, cancelRender} = useDelayRender();
  const [handle] = useState(() => delayRender('Font locali'));
  const [ready, setReady] = useState(false);
  const {style, captions, titles} = timeline;
  const sans = captions.length > 0 || titles.some(t => t.type === 'word' || t.before || t.after);
  const script = titles.some(t => t.type === 'hero');
  useEffect(() => {
    let active = true;
    const pending = [];
    if (sans) pending.push(loadFont({family: SANS, url: staticFile(style.sans), display: 'block'}));
    if (script) pending.push(loadFont({family: SCRIPT, url: staticFile(style.script), display: 'block'}));
    Promise.all(pending).then(() => {
      if (active) {
        setReady(true);
        continueRender(handle);
      }
    }).catch(err => cancelRender(err));
    return () => {active = false};
  }, [sans, script, style.sans, style.script, continueRender, cancelRender, handle]);
  return ready ? children : null;
};
