import React from 'react'; import {Composition} from 'remotion'; import {Kamal, KAMAL_FRAMES, FPS} from './Kamal';
export const Root = () => <Composition id="Kamal" component={Kamal} durationInFrames={KAMAL_FRAMES} fps={FPS} width={1080} height={1920}/>;
