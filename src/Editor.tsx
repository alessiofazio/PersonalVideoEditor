import {Audio} from '@remotion/media';
import {AbsoluteFill, Sequence, Track, staticFile} from 'remotion';
import {Captions} from './components/Captions';
import {HeroLockup} from './components/HeroLockup';
import {KineticWord} from './components/KineticWord';
import {Shot} from './components/Shot';
import {LocalFonts} from './fonts';
import type {Timeline} from './timeline';

export const Editor = (timeline: Timeline) => {
  const {clips, music, titles, style} = timeline;
  return (
    <AbsoluteFill style={{backgroundColor: style.background}}>
      <LocalFonts timeline={timeline}>
        <Track name="Montaggio">
          {clips.map(clip => (
            <Sequence key={clip.startFrame} from={clip.startFrame} name={clip.src}
              durationInFrames={clip.durationInFrames}>
              <Shot clip={clip} />
            </Sequence>
          ))}
        </Track>
        {music && <Audio name="Musica" src={staticFile(music.src)} volume={music.volume} />}
        {titles.map((title, i) => (
          <Sequence key={i} name={title.text} from={title.startFrame} durationInFrames={title.durationInFrames}>
            <AbsoluteFill style={{justifyContent: 'center',
              alignItems: title.type === 'hero' && title.align === 'left' ? 'flex-start'
                : title.type === 'hero' && title.align === 'right' ? 'flex-end' : 'center',
              paddingInline: timeline.width * style.safe.x,
              paddingTop: timeline.height * style.safe.top, paddingBottom: timeline.height * style.safe.bottom}}>
              {title.type === 'hero' ? <HeroLockup title={title} theme={style} /> :
                <KineticWord text={title.text} theme={style} />}
            </AbsoluteFill>
          </Sequence>
        ))}
        <Captions captions={timeline.captions} beatFrames={timeline.beatFrames} style={style} />
      </LocalFonts>
    </AbsoluteFill>
  );
};
