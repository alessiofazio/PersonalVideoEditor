import {Composition, getInputProps, registerRoot} from 'remotion';
import {Editor} from './Editor';
import type {Timeline} from './timeline';

const Root = () => (
  <Composition
    id="PersonalEditor"
    component={Editor}
    defaultProps={getInputProps() as Timeline}
    calculateMetadata={({props}) => {
      if (props.version !== 1) throw new Error('Avvia la composizione con npm run studio e una timeline v1 valida.');
      const {width, height, fps, durationInFrames} = props;
      return {width, height, fps, durationInFrames};
    }}
  />
);

registerRoot(Root);
