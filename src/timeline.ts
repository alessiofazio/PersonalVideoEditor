import type {Caption} from '@remotion/captions';

type Span = {startFrame: number; durationInFrames: number};
export type ShotLook = {
  lighting: 'cool' | 'blue' | 'red-blue';
  motion?: 'push' | 'pulse';
  impact?: 'rgb' | 'negative';
  matte?: number;
};
export type Clip = Span & {
  src: string;
  trimBefore: number;
  volume: number;
  flash: boolean;
  transition: 'cut' | 'fade';
  look?: ShotLook;
};
export type Hero = Span & {
  type: 'hero';
  text: string;
  before: string;
  after: string;
  dark: boolean;
  align?: 'left' | 'center' | 'right';
  size?: number;
};
export type Style = {
  sans: string;
  script: string;
  foreground: string;
  accent: string;
  background: string;
  gradient: boolean;
  caption?: {y: number; size: number};
  safe: {x: number; top: number; bottom: number};
};
export type Timeline = {
  version: 1;
  width: number;
  height: number;
  fps: number;
  durationInFrames: number;
  clips: Clip[];
  captions: Caption[];
  titles: (Hero | (Span & {type: 'word'; text: string}))[];
  music: null | {src: string; volume: number};
  beatFrames: number[];
  style: Style;
  export: {codec: 'h264'; audioCodec: 'aac'; crf: number};
};
