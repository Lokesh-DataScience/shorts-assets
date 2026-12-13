import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, spring, interpolate, Easing, staticFile, Img} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import timing from './timing.json';
import {COL, Rig, Lights, Atmos} from './lib3d';
import {BEATS, Ctx} from './beats';

export const FPS = 30;
const TR = 10;
type Line = {i: number; start: number; end: number; speech: number; part: number; say: string};
const LINES = timing.lines as Line[];
export const TOTAL_FRAMES = Math.ceil(timing.total * FPS);

const fontCss = `
@font-face { font-family: 'Baloo'; src: url('${staticFile('Baloo2-ExtraBold.ttf')}'); }
@font-face { font-family: 'Mukta'; src: url('${staticFile('Mukta-Bold.ttf')}'); }
`;

const CH_NAMES = ['', 'SIM BINDING KYA HAI?', 'RULE KYUN AAYA?', 'ASLI RULE KITNA SAKHT?', '10 DEC KA U-TURN', 'AAP PE KYA ASAR?'];

const lead = (l: Line) => Math.min(0.35, Math.max(0, (l.end - l.start - l.speech) / 2));

const mkCtx = (l: Line, f: number, fps: number, dur: number): Ctx => {
	const sp = (d = 0, damping = 13) => spring({frame: f - d, fps, config: {damping, mass: 0.8}});
	const low = l.say.toLowerCase();
	const kw = (w: string) => {
		const idx = low.indexOf(w.toLowerCase());
		const frac = idx < 0 ? 0 : idx / low.length;
		return Math.round((lead(l) + frac * l.speech) * fps);
	};
	const lin = (a: number, b: number, from = 0, to = 1) => interpolate(f, [a, b], [from, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
	return {f, fps, dur, sp, kw, lin};
};

/* ---------- HTML overlay pieces ---------- */
const Head = ({text, s, color = COL.yel, fg = COL.ink, top = 150, size = 64}: {text: string; s: number; color?: string; fg?: string; top?: number; size?: number}) => (
	<div style={{position: 'absolute', top, left: 0, right: 0, display: 'flex', justifyContent: 'center', transform: `translateY(${(1 - s) * -60}px) scale(${0.6 + 0.4 * s})`, opacity: Math.min(1, s * 1.5)}}>
		<div style={{background: color, color: fg, fontFamily: 'Baloo', fontSize: size, lineHeight: 1.05, padding: '14px 40px 6px', borderRadius: 18, transform: 'rotate(-1.5deg)', boxShadow: '0 14px 0 rgba(0,0,0,0.35)', textAlign: 'center', maxWidth: 1500}}>{text}</div>
	</div>
);
const Sub = ({text, s, color = '#fff', fg = COL.ink, top = 270}: {text: string; s: number; color?: string; fg?: string; top?: number}) => (
	<div style={{position: 'absolute', top, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: Math.min(1, s * 1.5), transform: `translateX(${(1 - s) * 120}px)`}}>
		<div style={{background: color, color: fg, fontFamily: 'Baloo', fontSize: 40, padding: '8px 28px 2px', borderRadius: 12, transform: 'rotate(1deg)', boxShadow: '0 8px 0 rgba(0,0,0,0.3)'}}>{text}</div>
	</div>
);
const Stamp = ({text, f, at, color = COL.red, x = 1350, y = 640, rot = -10}: {text: string; f: number; at: number; color?: string; x?: number; y?: number; rot?: number}) => {
	if (f < at) return null;
	const k = Math.min(1, (f - at) / 5);
	const sc = 2.2 - 1.2 * Easing.out(Easing.cubic)(k);
	return (
		<div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${sc})`, opacity: k, border: `10px solid ${color}`, color, fontFamily: 'Baloo', fontSize: 80, padding: '10px 36px 0', borderRadius: 16, background: 'rgba(24,27,38,0.55)', whiteSpace: 'nowrap', letterSpacing: 2}}>{text}</div>
	);
};
const Src = ({text}: {text: string}) => (
	<div style={{position: 'absolute', right: 40, bottom: 150, fontFamily: 'Mukta', fontSize: 26, color: '#c9cee0', background: 'rgba(0,0,0,0.45)', padding: '6px 16px', borderRadius: 8}}>{text}</div>
);

const Captions = ({l, f}: {l: Line; f: number}) => {
	const words = l.say.replace(/["“”]/g, '').split(/\s+/);
	const n = Math.max(1, Math.ceil(words.length / 7));
	const per = Math.ceil(words.length / n);
	const t = f / FPS - lead(l);
	const j = Math.max(0, Math.min(n - 1, Math.floor((t / Math.max(0.1, l.speech)) * n)));
	const txt = words.slice(j * per, (j + 1) * per).join(' ');
	return (
		<div style={{position: 'absolute', bottom: 46, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
			<div style={{background: '#fff', color: COL.ink, fontFamily: 'Mukta', fontSize: 46, padding: '6px 30px 2px', borderRadius: 16, boxShadow: '0 8px 0 rgba(0,0,0,0.3)'}}>{txt}</div>
		</div>
	);
};

const Chrome = ({part, T}: {part: number; T: number}) => (
	<>
		<div style={{position: 'absolute', top: 34, left: 40, display: 'flex', alignItems: 'center', gap: 14, background: 'rgba(0,0,0,0.55)', padding: '8px 22px 8px 10px', borderRadius: 40}}>
			<Img src={staticFile('logo.png')} style={{width: 56, height: 56, borderRadius: 28}} />
			<span style={{fontFamily: 'Baloo', fontSize: 34, color: '#fff', paddingTop: 6}}>KHABAR KA HISAB</span>
		</div>
		<div style={{position: 'absolute', top: 44, right: 40, display: 'flex', alignItems: 'center', gap: 10}}>
			{part >= 1 && part <= 5 ? <span style={{fontFamily: 'Baloo', fontSize: 30, color: COL.yel, marginRight: 12, paddingTop: 4}}>CH {part} • {CH_NAMES[part]}</span> : null}
			{[1, 2, 3, 4, 5].map((c) => <div key={c} style={{width: 70, height: 12, borderRadius: 6, background: c < part ? COL.yel : c === part ? COL.teal : 'rgba(255,255,255,0.22)'}} />)}
		</div>
		<div style={{position: 'absolute', top: 0, left: 0, height: 6, width: `${(T / TOTAL_FRAMES) * 100}%`, background: COL.red}} />
	</>
);

const BeatView = ({l, idx}: {l: Line; idx: number}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const dur = Math.round((l.end - l.start) * fps);
	const ctx = mkCtx(l, f, fps, dur);
	const b = BEATS[idx](ctx);
	const op = idx === 0 ? 1 : interpolate(f, [0, TR], [0, 1], {extrapolateRight: 'clamp'});
	const zoom = idx === 0 ? 1 : interpolate(f, [0, TR], [1.08, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
	return (
		<AbsoluteFill style={{opacity: op, transform: `scale(${zoom})`}}>
			<AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #252b40 0%, #181b26 60%, #12141c 100%)'}} />
			<ThreeCanvas width={1920} height={1080} camera={{fov: 42, position: [0, 0.4, 9]}}>
				<Rig dur={dur} {...(b.rig || {})} />
				<Lights tint={b.tint} />
				<Atmos seed={idx + 1} />
				{b.three}
			</ThreeCanvas>
			{b.head ? <Head text={b.head} s={ctx.sp(b.headAt ?? 3)} color={b.headCol} fg={b.headFg} /> : null}
			{b.sub ? <Sub text={b.sub} s={ctx.sp(b.subAt ?? 12)} color={b.subCol} fg={b.subFg} top={b.subTop} /> : null}
			{b.html}
			{b.stamp ? <Stamp text={b.stamp} f={f} at={b.stampAt ?? 20} color={b.stampCol} x={b.stampX} y={b.stampY} /> : null}
			{b.src ? <Src text={b.src} /> : null}
			{f < dur ? <Captions l={l} f={f} /> : null}
		</AbsoluteFill>
	);
};

export const Main = () => {
	const T = useCurrentFrame();
	const cur = LINES.reduce((a, l, i) => (l.start * FPS <= T ? i : a), 0);
	return (
		<AbsoluteFill style={{background: COL.bg}}>
			<style>{fontCss}</style>
			{LINES.map((l, i) => {
				const from = Math.round(l.start * FPS);
				const to = i === LINES.length - 1 ? TOTAL_FRAMES : Math.round(LINES[i + 1].start * FPS) + TR;
				return (
					<Sequence key={i} from={from} durationInFrames={to - from} layout="none">
						<AbsoluteFill><BeatView l={l} idx={i} /></AbsoluteFill>
					</Sequence>
				);
			})}
			<Chrome part={LINES[cur].part} T={T} />
		</AbsoluteFill>
	);
};
