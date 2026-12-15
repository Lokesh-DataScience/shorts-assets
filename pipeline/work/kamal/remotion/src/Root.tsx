import React from 'react'; import {Composition, Still} from 'remotion'; import {KThumb} from './KThumb'; import {Kamal, KAMAL_FRAMES, FPS} from './Kamal';
export const Root = () => (<><Composition id="Kamal" component={Kamal} durationInFrames={KAMAL_FRAMES} fps={FPS} width={1080} height={1920}/><Still id="KThumb" component={KThumb} width={1080} height={1920}/></>);
export const _unused = 0;
