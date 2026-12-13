import React from 'react'; import {Composition, Still} from 'remotion'; import {Main, TOTAL_FRAMES, FPS} from './Main'; import {Thumb} from './Thumb'; import {ShortMain, SHORT_FRAMES} from './ShortMain';
export const Root = () => (<>
<Composition id="Long" component={Main} durationInFrames={TOTAL_FRAMES} fps={FPS} width={1920} height={1080}/>
<Composition id="Short" component={ShortMain} durationInFrames={SHORT_FRAMES} fps={FPS} width={1080} height={1920}/>
<Still id="Thumb" component={Thumb} width={1280} height={720}/>
</>);
