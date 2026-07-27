import React from 'react';
import {AbsoluteFill} from 'remotion';
import {VIDEO} from './content';

export const Cover: React.FC = () => (
  <AbsoluteFill
    style={{
      backgroundColor: '#0D1723',
      backgroundImage:
        'radial-gradient(rgba(243,235,217,.055) .8px, transparent .8px), linear-gradient(rgba(67,198,180,.04) 1px, transparent 1px)',
      backgroundSize: '9px 9px, 72px 72px',
      color: '#F3EBD9',
      fontFamily: '"Microsoft YaHei", sans-serif',
      padding: '100px 76px',
    }}
  >
    <div
      style={{
        display: 'inline-flex',
        alignSelf: 'flex-start',
        padding: '12px 22px',
        borderRadius: 999,
        border: '2px solid #43C6B4',
        color: '#43C6B4',
        fontSize: 28,
        fontWeight: 800,
      }}
    >
      论文证据解读
    </div>
    <div style={{marginTop: 100, fontSize: 102, lineHeight: 1.08, fontWeight: 900}}>
      {VIDEO.title}
    </div>
    <div style={{marginTop: 44, color: '#F27A54', fontSize: 44, lineHeight: 1.4, fontWeight: 800}}>
      {VIDEO.subtitle}
    </div>
    <div
      style={{
        marginTop: 120,
        flex: 1,
        borderRadius: 42,
        border: '3px solid #385066',
        background: 'linear-gradient(135deg, rgba(67,198,180,.14), rgba(242,122,84,.14))',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        textAlign: 'center',
        color: '#9BA9B6',
        fontSize: 38,
        fontWeight: 700,
      }}
    >
      替换为一个主视觉和一个关键数字
    </div>
    <div style={{marginTop: 64, textAlign: 'center', color: '#9BA9B6', fontSize: 30, fontWeight: 700}}>
      动物证据不能直接外推到患者
    </div>
  </AbsoluteFill>
);
