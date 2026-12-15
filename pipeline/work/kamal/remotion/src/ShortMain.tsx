import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, spring, interpolate, Easing, staticFile, Img} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import timing from './timing.json';
import {COL, Rig, Lights, Atmos} from './lib3d';
import {BEATS, Ctx} from './beats';

const FPS = 30;
const TR = 10;
type Line = {i: number; start: number; end: number; speech: number; part: number; say: string};
const ALL = timing.lines as Line[];
export const SHORT_SEQ = (timing.lines as any[]).map((_, i) => i);
const SEGS = (() => {
	let t = 0;
	return SHORT_SEQ.map((i) => { const l = ALL[i]; const d = l.end - l.start; const seg = {l, at: t, d}; t += d; return seg; });
})();
export const SHORT_FRAMES = Math.ceil(SEGS.reduce((a, s) => a + s.d, 0) * FPS);

const css = `
@font-face { font-family: 'Baloo'; src: url('${staticFile('Baloo2-ExtraBold.ttf')}'); }
@font-face { font-family: 'Mukta'; src: url('${staticFile('Mukta-Bold.ttf')}'); }
`;
const lead = (l: Line) => Math.min(0.35, Math.max(0, (l.end - l.start - l.speech) / 2));

const mkCtx = (l: Line, f: number, fps: number, dur: number): Ctx => {
	const sp = (d = 0, damping = 13) => spring({frame: f - d, fps, config: {damping, mass: 0.8}});
	const low = l.say.toLowerCase();
	const kw = (w: string) => { const idx = low.indexOf(w.toLowerCase()); return Math.round((lead(l) + (idx < 0 ? 0 : idx / low.length) * l.speech) * fps); };
	const lin = (a: number, b: number, from = 0, to = 1) => interpolate(f, [a, b], [from, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
	return {v: true, f, fps, dur, sp, kw, lin};
};

const Tag = ({text, s, color, fg, top, size}: {text: string; s: number; color: string; fg: string; top: number; size: number}) => (
	<div style={{position: 'absolute', top, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: Math.min(1, s * 1.5), transform: `translateY(${(1 - s) * -50}px) scale(${0.6 + 0.4 * s})`}}>
		<div style={{background: color, color: fg, fontFamily: 'Baloo', fontSize: size, lineHeight: 1.08, padding: '14px 30px 4px', borderRadius: 18, transform: 'rotate(-1.5deg)', boxShadow: '0 12px 0 rgba(0,0,0,0.35)', textAlign: 'center', maxWidth: 960}}>{text}</div>
	</div>
);

const Captions = ({l, f}: {l: Line; f: number}) => {
	const words = l.say.replace(/["“”]/g, '').split(/\s+/);
	const n = Math.max(1, Math.ceil(words.length / 5));
	const per = Math.ceil(words.length / n);
	const t = f / FPS - lead(l);
	const j = Math.max(0, Math.min(n - 1, Math.floor((t / Math.max(0.1, l.speech)) * n)));
	return (
		<div style={{position: 'absolute', top: 1480, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
			<div style={{background: '#fff', color: COL.ink, fontFamily: 'Mukta', fontSize: 56, padding: '8px 30px 2px', borderRadius: 18, boxShadow: '0 8px 0 rgba(0,0,0,0.3)', maxWidth: 960, textAlign: 'center'}}>{words.slice(j * per, (j + 1) * per).join(' ')}</div>
		</div>
	);
};

const Beat = ({l, idx, d}: {l: Line; idx: number; d: number}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const dur = Math.round(d * fps);
	const c = mkCtx(l, f, fps, dur);
	const b = BEATS[idx](c);
	const op = idx === 0 ? 1 : interpolate(f, [0, TR], [0, 1], {extrapolateRight: 'clamp'});
	const zoom = idx === 0 ? 1 : interpolate(f, [0, TR], [1.08, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
	const st = b.stamp && f >= (b.stampAt ?? 20) ? Math.min(1, (f - (b.stampAt ?? 20)) / 5) : 0;
	return (
		<AbsoluteFill style={{opacity: op, transform: `scale(${zoom})`}}>
			<AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, #262c42 0%, #181b26 60%, #12141c 100%)'}} />
			<ThreeCanvas width={1080} height={1920} camera={{fov: 50, position: [0, 0.4, 12]}}>
				<Rig dur={dur} {...(b.rig || {})} zMul={1.3} />
				<Lights tint={b.tint} />
				<Atmos seed={l.i + 1} />
				{b.three}
			</ThreeCanvas>
			{b.head ? <Tag text={b.head} s={c.sp(b.headAt ?? 3)} color={b.headCol ?? COL.yel} fg={b.headFg ?? COL.ink} top={250} size={68} /> : null}
			{b.sub ? <Tag text={b.sub} s={c.sp(b.subAt ?? 12)} color={b.subCol ?? '#fff'} fg={b.subFg ?? COL.ink} top={1300} size={44} /> : null}
			{st > 0 ? (
				<div style={{position: 'absolute', left: 540, top: 1130, transform: `translate(-50%,-50%) rotate(-8deg) scale(${2.2 - 1.2 * Easing.out(Easing.cubic)(st)})`, opacity: st, border: `10px solid ${b.stampCol ?? COL.red}`, color: b.stampCol ?? COL.red, fontFamily: 'Baloo', fontSize: 86, padding: '10px 36px 0', borderRadius: 16, background: 'rgba(24,27,38,0.6)', whiteSpace: 'nowrap'}}>{b.stamp}</div>
			) : null}
			{b.src ? <div style={{position: 'absolute', right: 40, top: 1400, fontFamily: 'Mukta', fontSize: 28, color: '#c9cee0', background: 'rgba(0,0,0,0.5)', padding: '4px 14px', borderRadius: 8}}>{b.src}</div> : null}
			{f < dur ? <Captions l={l} f={f} /> : null}
		</AbsoluteFill>
	);
};

export const ShortMain = () => {
	const T = useCurrentFrame();
	return (
		<AbsoluteFill style={{background: COL.bg}}>
			<style>{css}</style>
			{SEGS.map((s, k) => {
				const from = Math.round(s.at * FPS);
				const to = k === SEGS.length - 1 ? SHORT_FRAMES : Math.round(SEGS[k + 1].at * FPS) + TR;
				return <Sequence key={k} from={from} durationInFrames={to - from} layout="none"><AbsoluteFill><Beat l={s.l} idx={k} d={s.d} /></AbsoluteFill></Sequence>;
			})}
			<div style={{position: 'absolute', top: 90, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
				<div style={{display: 'flex', alignItems: 'center', gap: 14, background: 'rgba(0,0,0,0.55)', padding: '8px 24px 8px 10px', borderRadius: 40}}>
					<Img src={staticFile('logo.png')} style={{width: 60, height: 60, borderRadius: 30}} />
					<span style={{fontFamily: 'Baloo', fontSize: 36, color: '#fff', paddingTop: 6}}>KHABAR KA HISAB</span>
				</div>
			</div>
			<div style={{position: 'absolute', top: 0, left: 0, height: 8, width: `${(T / SHORT_FRAMES) * 100}%`, background: COL.red}} />
		</AbsoluteFill>
	);
};
