import React from 'react';
import { Composition } from 'remotion';
import { FPS, H, TOTAL, W } from './theme';
import { Launch, Reframed } from './Launch';
import { Avatar, Banner, ChannelIntro } from './channel';

// Launch: 1920 x 1080 master. LaunchSquare 1080 x 1080 and LaunchVertical 1080 x 1920: the same scenes cropped from the centre.
export const Root: React.FC = () => (
  <>
    <Composition id="Launch" component={Launch} durationInFrames={TOTAL} fps={FPS} width={W} height={H} />
    <Composition id="ChannelAvatar" component={Avatar} durationInFrames={1} fps={30} width={800} height={800} />
    <Composition id="ChannelBanner" component={Banner} durationInFrames={1} fps={30} width={2560} height={1440} />
    <Composition id="ChannelIntro" component={ChannelIntro} durationInFrames={180} fps={30} width={1920} height={1080} />
    <Composition id="LaunchSquare" component={() => <Reframed width={1080} height={1080} />} durationInFrames={TOTAL} fps={FPS} width={1080} height={1080} />
    <Composition id="LaunchVertical" component={() => <Reframed width={1080} height={1920} />} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
  </>
);
