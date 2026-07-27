export const VIDEO = {
  title: '替换为医学证据标题',
  subtitle: '替换为准确、克制的副标题',
  brand: '医学证据解读',
  audioFile: 'narration.wav',
  fps: 30,
  durationInFrames: 2700,
  width: 1080,
  height: 1920,
};

export type Caption = {start: number; end: number; text: string};
export type Shot = {
  start: number;
  end: number;
  label: string;
  title: string;
  body: string;
  citation?: string;
  accent: 'immune' | 'risk' | 'uncertain';
};

// Speech captions must reproduce the final narration. Keep argument labels in `shots`.
export const speechCaptions: Caption[] = [
  {start: 0.1, end: 6.5, text: '替换为最终配音对应的字幕。'},
];

export const shots: Shot[] = [
  {
    start: 0,
    end: 18,
    label: '01 问题',
    title: '替换为核心研究问题',
    body: '用一个空间关系呈现问题，不逐字重复旁白。',
    citation: 'Author et al., Journal, Year',
    accent: 'risk',
  },
  {
    start: 18,
    end: 45,
    label: '02 证据',
    title: '替换为最重要的数据',
    body: '代码绘制比较、时间线或效应量。',
    citation: 'Author et al., Journal, Year · Fig. X',
    accent: 'immune',
  },
  {
    start: 45,
    end: 70,
    label: '03 边界',
    title: '相关不等于全部因果',
    body: '把反证、替代解释和未解决路径留在画面中。',
    citation: 'Primary sources',
    accent: 'uncertain',
  },
  {
    start: 70,
    end: 90,
    label: '04 建议',
    title: '替换为可执行的研究建议',
    body: '报告混杂轨迹、使用替代模型，并加入人体样本验证。',
    citation: 'Validation sources',
    accent: 'immune',
  },
];
