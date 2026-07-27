import React from 'react';
import {Composition} from 'remotion';
import {Cover} from './Cover';
import {VIDEO} from './content';
import {Video} from './Video';

export const Root: React.FC = () => (
  <>
    <Composition
      id="BiomedicalEvidenceVideo"
      component={Video}
      durationInFrames={VIDEO.durationInFrames}
      fps={VIDEO.fps}
      width={VIDEO.width}
      height={VIDEO.height}
    />
    <Composition
      id="BiomedicalEvidenceCover"
      component={Cover}
      durationInFrames={1}
      fps={VIDEO.fps}
      width={VIDEO.width}
      height={VIDEO.height}
    />
  </>
);
