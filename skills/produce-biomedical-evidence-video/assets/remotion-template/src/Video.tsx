import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {shots, Shot, speechCaptions, VIDEO} from './content';

const C = {
  bg: '#0D1723',
  paper: '#F3EBD9',
  muted: '#9BA9B6',
  immune: '#43C6B4',
  risk: '#F27A54',
  uncertain: '#A98BD4',
  line: '#385066',
  dark: '#09111A',
};

const second = (value: number) => Math.round(value * VIDEO.fps);

const Grid: React.FC = () => (
  <AbsoluteFill
    style={{
      backgroundColor: C.bg,
      backgroundImage:
        'radial-gradient(rgba(243,235,217,.055) .8px, transparent .8px), linear-gradient(rgba(67,198,180,.04) 1px, transparent 1px), linear-gradient(90deg, rgba(67,198,180,.04) 1px, transparent 1px)',
      backgroundSize: '9px 9px, 72px 72px, 72px 72px',
    }}
  />
);

const Subtitle: React.FC = () => {
  const frame = useCurrentFrame();
  const cue = speechCaptions.find(
    (item) => frame >= second(item.start) && frame < second(item.end),
  );
  if (!cue) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: 64,
        right: 64,
        bottom: 86,
        minHeight: 150,
        padding: '24px 34px',
        borderRadius: 24,
        border: `1px solid ${C.line}`,
        background: 'rgba(4,10,16,.84)',
        color: C.paper,
        font: '42px/1.45 "Microsoft YaHei", sans-serif',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        textAlign: 'center',
      }}
    >
      {cue.text}
    </div>
  );
};

const Chrome: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const shot = shots.find(
    (item) => frame >= second(item.start) && frame < second(item.end),
  );
  return (
    <>
      <div
        style={{
          position: 'absolute',
          top: 54,
          left: 54,
          right: 54,
          display: 'flex',
          justifyContent: 'space-between',
          color: C.muted,
          font: '24px "Microsoft YaHei", sans-serif',
        }}
      >
        <span>{VIDEO.brand}</span>
        <span>{shot?.label ?? ''}</span>
      </div>
      <div
        style={{
          position: 'absolute',
          left: 54,
          right: 54,
          top: 104,
          height: 4,
          background: C.line,
        }}
      >
        <div
          style={{
            width: `${(frame / durationInFrames) * 100}%`,
            height: '100%',
            background: C.paper,
          }}
        />
      </div>
    </>
  );
};

const Transition: React.FC = () => {
  const frame = useCurrentFrame();
  const boundaries = shots.slice(1).map((item) => second(item.start));
  const boundary = boundaries.find((item) => Math.abs(frame - item) <= 6);
  if (boundary === undefined) return null;
  const strength = interpolate(Math.abs(frame - boundary), [0, 6], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });
  return (
    <div
      style={{
        position: 'absolute',
        left: 64,
        right: 64,
        top: '50%',
        height: 3,
        borderRadius: 999,
        background: `linear-gradient(90deg, transparent, ${C.immune}, ${C.paper}, ${C.risk}, transparent)`,
        opacity: 0.45 * strength,
        transform: `scaleX(${0.35 + 0.65 * strength})`,
      }}
    />
  );
};

const Scene: React.FC<{shot: Shot; duration: number}> = ({shot, duration}) => {
  const frame = useCurrentFrame();
  const enter = interpolate(frame, [0, 8], [0.62, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });
  const exit = interpolate(frame, [Math.max(0, duration - 6), duration], [1, 0.62], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const accent = C[shot.accent];
  return (
    <AbsoluteFill
      style={{
        padding: '170px 70px 320px',
        alignItems: 'center',
        justifyContent: 'center',
        opacity: Math.min(enter, exit),
      }}
    >
      <div
        style={{
          color: C.paper,
          font: '900 76px/1.2 "Microsoft YaHei", sans-serif',
          textAlign: 'center',
        }}
      >
        {shot.title}
      </div>
      <div style={{height: 70}} />
      <div
        style={{
          width: 890,
          minHeight: 560,
          borderRadius: 38,
          border: `3px solid ${accent}`,
          background: C.paper,
          color: C.dark,
          padding: '60px 55px',
          boxShadow: '0 30px 75px rgba(0,0,0,.34)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          textAlign: 'center',
          font: '700 46px/1.55 "Microsoft YaHei", sans-serif',
        }}
      >
        {shot.body}
      </div>
      {shot.citation ? (
        <div
          style={{
            position: 'absolute',
            left: 64,
            bottom: 350,
            color: C.muted,
            font: '22px "Microsoft YaHei", sans-serif',
          }}
        >
          {shot.citation}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

export const Video: React.FC = () => (
  <AbsoluteFill>
    <Grid />
    <Audio src={staticFile(VIDEO.audioFile)} />
    {shots.map((shot) => {
      const from = second(shot.start);
      const duration = second(shot.end) - from;
      return (
        <Sequence key={shot.label} from={from} durationInFrames={duration}>
          <Scene shot={shot} duration={duration} />
        </Sequence>
      );
    })}
    <Transition />
    <Chrome />
    <Subtitle />
  </AbsoluteFill>
);
