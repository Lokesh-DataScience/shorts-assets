import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, spring, interpolate, Easing, staticFile, Img} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {RoundedBox} from '@react-three/drei';
import timing from './timing.json';
import amp from './amp.json';
import mouth from './mouth.json';
import {COL, Rig, Lights, Atmos, T3, Mat, Btn, Check, Cross, Person, Doc, Calendar, Tile} from './lib3d';

export const FPS = 30;
const TR = 10;
type Line = {i: number; start: number; end: number; speech: number; say: string};
const LINES = timing.lines as Line[];
export const KAMAL_FRAMES = Math.ceil(timing.total * FPS);
const W = '#fff';
const GOLD = '#F5C542';
const PINK = '#FF6FA5';

const css = `
@font-face { font-family: 'Baloo'; src: url('${staticFile('Baloo2-ExtraBold.ttf')}'); }
@font-face { font-family: 'Mukta'; src: url('${staticFile('Mukta-Bold.ttf')}'); }
`;
const lead = (l: Line) => Math.min(0.35, Math.max(0, (l.end - l.start - l.speech) / 2));
type C = {f: number; sp: (d?: number, damping?: number) => number; kw: (w: string) => number; lin: (a: number, b: number) => number};
const fl = (f: number, a = 0.1, s = 30, ph = 0) => Math.sin(f / s + ph) * a;

/* ---------- extra 3D props ---------- */
const Coin = ({spin = 0}: {spin?: number}) => (
	<group rotation={[Math.PI / 2, 0, spin]}>
		<mesh><cylinderGeometry args={[0.55, 0.55, 0.12, 40]} /><Mat color={GOLD} metal={0.85} rough={0.25} /></mesh>
		<group position={[0, 0.07, 0]} rotation={[-Math.PI / 2, 0, 0]}><T3 text="Rs" size={0.32} color="#b8860b" depth={0.03} emissive={0} /></group>
	</group>
);
const Notes = ({n = 5, color = '#3BAA5C'}: {n?: number; color?: string}) => (
	<group>
		{Array.from({length: n}, (_, i) => (
			<group key={i} position={[fl(i, 0.05, 1), i * 0.09, 0]} rotation={[0, fl(i, 0.15, 1.3), 0]}>
				<mesh><boxGeometry args={[1.8, 0.07, 0.9]} /><Mat color={color} rough={0.6} /></mesh>
				<mesh position={[0, 0.04, 0]}><boxGeometry args={[0.5, 0.01, 0.92]} /><Mat color="#d9f2df" /></mesh>
			</group>
		))}
	</group>
);
const Lotus = ({open = 1}: {open?: number}) => (
	<group>
		{Array.from({length: 8}, (_, i) => (
			<group key={i} rotation={[0, (i / 8) * Math.PI * 2, 0]}>
				<mesh position={[0, 0.45, 0.45]} rotation={[0.35 + (1 - open) * 0.9, 0, 0]} scale={[0.32, 0.75, 0.14]}><sphereGeometry args={[1, 24, 16]} /><Mat color={i % 2 ? PINK : '#ff9cc2'} rough={0.5} emissive={0.15} /></mesh>
			</group>
		))}
		<mesh position={[0, 0.35, 0]}><sphereGeometry args={[0.3, 24, 16]} /><Mat color={GOLD} emissive={0.2} /></mesh>
		<mesh position={[0, -0.05, 0]} scale={[1.6, 0.15, 1.6]}><sphereGeometry args={[1, 32, 16]} /><Mat color="#2e9a52" /></mesh>
	</group>
);
const Card = ({text, color, w = 4.2, h = 1.0, size = 0.38, fg = W}: {text: string; color: string; w?: number; h?: number; size?: number; fg?: string}) => (
	<group>
		<RoundedBox args={[w, h, 0.25]} radius={0.18} smoothness={4}><Mat color={color} emissive={0.15} /></RoundedBox>
		<group position={[0, 0, 0.16]}><T3 text={text} size={Math.min(size, (w * 0.84) / (text.length * 0.84))} color={fg} depth={0.05} /></group>
	</group>
);

type B = {three: React.ReactNode; head?: string; headCol?: string; headFg?: string; sub?: string; subAt?: number; subCol?: string; subFg?: string; stamp?: string; stampAt?: number; stampCol?: string};

const BEATS: ((c: C) => B)[] = [
	(c) => ({
		three: (
			<group>
				<group position={[0, 0.55 + fl(c.f), 0]} rotation={[0, fl(c.f, 0.25, 40), 0]} scale={c.sp(0)}><T3 text="Rs 20,000" size={0.85} color={GOLD} depth={0.25} /></group>
				{[-2.2, 2.2].map((x, i) => <group key={i} position={[x, -2.0 + fl(c.f, 0.15, 20, i), 0]} scale={c.sp(4 + i * 3)}><Coin spin={c.f / 12 + i} /></group>)}
				<group position={[0, -0.75, 0.3]} scale={c.sp(c.kw('10 lakh'))} rotation={[0, fl(c.f, 0.15, 35), 0]}><Card text="10 LAKH LOAN: 0% BYAAJ" color={COL.teal} w={4.8} /></group>
			</group>
		),
		head: 'UP KI MAHILAON KO ₹20,000!', headCol: COL.red, headFg: W,
	}),
	(c) => ({
		three: <group position={[0, 0.2, 0]} scale={c.sp(c.kw('follow') - 6) * (1 + 0.04 * Math.sin(c.f / 4))}><Btn label="+ FOLLOW" color={COL.red} w={3.6} h={1.2} /></group>,
		head: 'POORI JAANKARI KE LIYE', headCol: W,
	}),
	(c) => ({
		three: (
			<group>
				<group position={[0, -0.3, 0]} rotation={[0.25, c.f / 60, 0]} scale={c.sp(0) * 1.05}><Lotus open={c.lin(0, 25)} /></group>
				<group position={[0, 1.05, 0.5]} scale={c.sp(c.kw('kamal'))}><T3 text="CM KAMAL YOJANA" size={0.4} color={W} /></group>
			</group>
		),
		head: 'YOGI SARKAR KA ELAAN', headCol: COL.yel,
	}),
	(c) => ({
		three: (
			<group>
				<group position={[0, 1.05, 0]} scale={c.sp(c.kw('60,000'))}><T3 text="Rs 60,000 CRORE" size={0.55} color={GOLD} /></group>
				<group position={[0, -0.45, 0]}>
					{[-2, -1, 0, 1, 2].map((x, i) => <group key={i} position={[x * 0.95, fl(c.f, 0.08, 20, i), 0]} scale={c.sp(c.kw('3 crore') + i * 3) * 0.75}><Person color={i % 2 ? PINK : COL.purple} /></group>)}
				</group>
				<group position={[0, -1.55, 0.3]} scale={c.sp(c.kw('3 crore') + 12)}><T3 text="3 CRORE MAHILAYEIN" size={0.36} color={PINK} /></group>
			</group>
		),
		head: '60,000 CRORE KI YOJANA', headCol: W,
	}),
	(c) => ({
		three: (
			<group position={[0, -0.6, 0]}>
				<group position={[-1.5, 0, 0]} scale={c.sp(c.kw('pehle'))}><Notes n={6} /><group position={[0, 1.2, 0]}><T3 text="10,000" size={0.38} color={W} /></group></group>
				<group position={[0, 0.5, 0]} scale={c.sp(c.kw('doosri'))}><T3 text="+" size={0.6} color={COL.yel} /></group>
				<group position={[1.5, 0, 0]} scale={c.sp(c.kw('doosri') + 4)}><Notes n={6} /><group position={[0, 1.2, 0]}><T3 text="10,000" size={0.38} color={W} /></group></group>
				<group position={[0, -0.9, 0.6]} scale={c.sp(c.kw('kul'))}><Card text="KUL Rs 20,000" color={COL.green} w={3.8} size={0.45} /></group>
			</group>
		),
		head: 'PEHLE ₹10,000 SEED MONEY', headCol: COL.green, headFg: W,
	}),
	(c) => ({
		three: (
			<group>
				<group position={[0, 0.7 + fl(c.f), 0]} scale={c.sp(0)} rotation={[0, fl(c.f, 0.2, 40), 0]}><T3 text="5-10 LAKH" size={0.8} color={COL.teal} depth={0.22} /></group>
				<group position={[0, -0.5, 0.3]} scale={c.sp(c.kw('bina byaaj'))}><Card text="0% BYAAJ LOAN" color={COL.blue} w={4.2} /></group>
			</group>
		),
		head: 'BINA BYAAJ LOAN', headCol: COL.teal, headFg: W,
		stamp: 'WAPAS CHUKANA HOGA!', stampAt: c.kw('wapas'), stampCol: COL.yel,
	}),
	(c) => ({
		three: <group position={[0, 0.2, 0]} scale={c.sp(c.kw('like') - 6) * (1 + 0.05 * Math.sin(c.f / 4))}><Btn label="LIKE" color={COL.blue} w={3.2} h={1.25} /></group>,
		head: 'KAAM KI LAGI?', headCol: COL.yel,
		sub: 'GHAR KI MAHILAON KO BHEJO', subAt: c.kw('ghar'),
	}),
	(c) => {
		const rows: [string, string][] = [['UMAR 18-60 SAAL', '18'], ['UP VOTER LIST MEIN NAAM', 'voter'], ['1 PARIVAAR = 1 MAHILA', 'ek parivaar']];
		return {
			three: (
				<group position={[0, 0.1, 0]}>
					{rows.map(([t, w], i) => (
						<group key={i} position={[0.1, 1.2 - i * 1.2, 0]} scale={c.sp(c.kw(w) - 3)}>
							<group position={[0.3, 0, 0]}><Card text={t} color={W} fg={COL.ink} w={4.2} h={0.9} size={0.3} /></group>
							<group position={[-2.3, 0, 0.2]}><Check s={0.5} /></group>
						</group>
					))}
				</group>
			),
			head: 'KAUN APPLY KAR SAKTA HAI?', headCol: COL.green, headFg: W,
		};
	},
	(c) => ({
		three: (
			<group>
				{[['SARKARI NAUKRI', 'sarkari'], ['INCOME TAX WALE GHAR', 'income']].map(([t, w], i) => (
					<group key={i} position={[0, 0.7 - i * 1.4, 0]} scale={c.sp(c.kw(w) - 3)} rotation={[0, fl(c.f, 0.12, 30, i), 0]}>
						<Card text={t} color={COL.red} w={4.4} size={0.34} />
						<group position={[2.3, 0.4, 0.3]}><Cross s={0.45} color={COL.yel} /></group>
					</group>
				))}
			</group>
		),
		head: 'YE LOG BAHAR', headCol: COL.red, headFg: W,
	}),
	(c) => ({
		three: (
			<group>
				{[['SACHIVALAY', 'sachivalay', COL.teal], ['CSC', 'csc', COL.blue], ['SHAHRI KENDRA', 'shahri', COL.purple]].map(([t, w, col], i) => (
					<group key={i} position={[-0.9, 1.25 - i * 1.0, 0]} scale={c.sp(c.kw(w) - 3)}><Card text={t} color={col} w={3.2} h={0.8} size={0.3} /></group>
				))}
				<group position={[1.75, 0.2, 0.2]} rotation={[0, -0.3, 0]} scale={c.sp(c.kw('22')) * 0.55}><Calendar top="DEC" big="22" /></group>
			</group>
		),
		head: 'FORM KAHAN BHAREIN?', headCol: W,
		sub: '22 DECEMBER TAK CAMP', subAt: c.kw('22'), subCol: COL.yel,
	}),
	(c) => ({
		three: (
			<group>
				<group position={[-0.7, 0, 0]} rotation={[0, 0.3 + fl(c.f, 0.15, 40), 0]} scale={c.sp(0) * 0.7}><Doc title="GUIDELINES" color={COL.grey} /></group>
				<group position={[1.4, 0.3, 0.5]} rotation={[0, fl(c.f, 0.6, 25), 0]} scale={c.sp(6)}><T3 text="?" size={1.3} color={COL.yel} depth={0.3} /></group>
			</group>
		),
		head: 'OFFICIAL GUIDELINES ABHI BAAKI', headCol: COL.grey, headFg: W,
	}),
	(c) => ({
		three: <group position={[0, 0.2, 0]} scale={c.sp(c.kw('comment') - 6) * (1 + 0.04 * Math.sin(c.f / 4))}><Btn label="COMMENT KARO" color={COL.orange} w={5.0} h={1.1} /></group>,
		head: 'AAPKE GHAR MEIN KAUN APPLY KAREGA?', headCol: COL.yel,
	}),
];

const Tag = ({text, s, color, fg, top, size}: {text: string; s: number; color: string; fg: string; top: number; size: number}) => (
	<div style={{position: 'absolute', top, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: Math.min(1, s * 1.5), transform: `translateY(${(1 - s) * -40}px) scale(${0.6 + 0.4 * s})`}}>
		<div style={{background: color, color: fg, fontFamily: 'Baloo', fontSize: size, lineHeight: 1.08, padding: '14px 30px 4px', borderRadius: 18, transform: 'rotate(-1.5deg)', boxShadow: '0 12px 0 rgba(0,0,0,0.35)', textAlign: 'center', maxWidth: 980}}>{text}</div>
	</div>
);

const Captions = ({l, f}: {l: Line; f: number}) => {
	const words = l.say.replace(/["“”]/g, '').split(/\s+/);
	const n = Math.max(1, Math.ceil(words.length / 5));
	const per = Math.ceil(words.length / n);
	const t = f / FPS - lead(l);
	const j = Math.max(0, Math.min(n - 1, Math.floor((t / Math.max(0.1, l.speech)) * n)));
	return (
		<div style={{position: 'absolute', top: 1005, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
			<div style={{background: '#fff', color: COL.ink, fontFamily: 'Mukta', fontSize: 50, padding: '6px 28px 0', borderRadius: 16, boxShadow: '0 8px 0 rgba(0,0,0,0.3)', maxWidth: 980, textAlign: 'center'}}>{words.slice(j * per, (j + 1) * per).join(' ')}</div>
		</div>
	);
};

const BeatView = ({l, idx}: {l: Line; idx: number}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const dur = Math.round((l.end - l.start) * fps);
	const low = l.say.toLowerCase();
	const c: C = {
		f,
		sp: (d = 0, damping = 13) => spring({frame: f - d, fps, config: {damping, mass: 0.8}}),
		kw: (w) => { const k = low.indexOf(w.toLowerCase()); return Math.round((lead(l) + (k < 0 ? 0 : k / low.length) * l.speech) * fps); },
		lin: (a, b) => interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)}),
	};
	const b = BEATS[idx](c);
	const op = idx === 0 ? 1 : interpolate(f, [0, TR], [0, 1], {extrapolateRight: 'clamp'});
	const st = b.stamp && f >= (b.stampAt ?? 20) ? Math.min(1, (f - (b.stampAt ?? 20)) / 5) : 0;
	return (
		<AbsoluteFill style={{opacity: op}}>
			<div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 1000}}>
				<ThreeCanvas width={1080} height={1000} camera={{fov: 40, position: [0, 0.4, 11]}}>
					<Rig dur={dur} zMul={1.25} y={0.2} look={[0, 0.0, 0]} />
					<Lights />
					<Atmos seed={idx + 3} />
					{b.three}
				</ThreeCanvas>
			</div>
			{b.head ? <Tag text={b.head} s={c.sp(3)} color={b.headCol ?? COL.yel} fg={b.headFg ?? COL.ink} top={150} size={62} /> : null}
			{b.sub ? <Tag text={b.sub} s={c.sp(b.subAt ?? 12)} color={b.subCol ?? '#fff'} fg={b.subFg ?? COL.ink} top={890} size={42} /> : null}
			{st > 0 ? (
				<div style={{position: 'absolute', left: 540, top: 800, transform: `translate(-50%,-50%) rotate(-7deg) scale(${2.2 - 1.2 * Easing.out(Easing.cubic)(st)})`, opacity: st, border: `9px solid ${b.stampCol ?? COL.red}`, color: b.stampCol ?? COL.red, fontFamily: 'Baloo', fontSize: 72, padding: '8px 30px 0', borderRadius: 16, background: 'rgba(24,27,38,0.7)', whiteSpace: 'nowrap'}}>{b.stamp}</div>
			) : null}
			{f < dur ? <Captions l={l} f={f} /> : null}
		</AbsoluteFill>
	);
};

/* news anchor: bottom of frame, subtle talking motion driven by the voice level */
const Anchor = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const a = (amp as number[])[Math.min(f, (amp as number[]).length - 1)] || 0;
	const enter = spring({frame: f, fps, config: {damping: 16}});
	const bob = a * 7 + Math.sin(f / 22) * 2;
	const tilt = Math.sin(f / 37) * 0.6 + (a - 0.4) * 0.5;
	const breathe = 1 + Math.sin(f / 45) * 0.004;
	return (
		<>
			<div style={{position: 'absolute', left: 140, top: 1110, width: 800, height: 800, borderRadius: '50%', background: 'radial-gradient(circle, rgba(0,191,165,0.28) 0%, rgba(0,0,0,0) 65%)'}} />
			<Img src={staticFile(`mouth/${(mouth as string[])[Math.min(f, (mouth as string[]).length - 1)] ?? 's_closed'}.png`)} style={{position: 'absolute', left: 540 - 400, top: 1095 + (1 - enter) * 500 - bob, width: 800, transform: `rotate(${tilt}deg) scale(${breathe})`, transformOrigin: '50% 100%'}} />
		</>
	);
};

const LowerThird = () => {
	const f = useCurrentFrame();
	const blink = Math.floor(f / 15) % 2 === 0;
	return (
		<div style={{position: 'absolute', left: 0, right: 0, top: 1640}}>
			<div style={{display: 'flex', alignItems: 'stretch', margin: '0 40px', boxShadow: '0 10px 0 rgba(0,0,0,0.4)'}}>
				<div style={{background: COL.red, color: '#fff', fontFamily: 'Baloo', fontSize: 40, padding: '12px 22px 4px', display: 'flex', alignItems: 'center', gap: 10}}>
					<span style={{width: 18, height: 18, borderRadius: 9, background: blink ? '#fff' : 'transparent', border: '3px solid #fff', display: 'inline-block', marginBottom: 6}} />LIVE
				</div>
				<div style={{flex: 1, background: '#fff', color: COL.ink, fontFamily: 'Baloo', fontSize: 44, padding: '12px 22px 4px', display: 'flex', alignItems: 'center', gap: 14}}>
					<Img src={staticFile('logo.png')} style={{width: 52, height: 52, borderRadius: 26, marginBottom: 6}} />KHABAR KA HISAB
				</div>
			</div>
			<div style={{margin: '0 40px', background: COL.yel, color: COL.ink, fontFamily: 'Mukta', fontSize: 34, padding: '6px 22px 2px', whiteSpace: 'nowrap', overflow: 'hidden'}}>
				<span style={{display: 'inline-block', transform: `translateX(${-((f * 4) % 1400)}px)`}}>CM KAMAL YOJANA • ₹20,000 SAHAYATA • ₹5-10 LAKH BINA BYAAJ LOAN • 18-60 SAAL KI MAHILAYEIN • 22 DEC TAK CAMP • CM KAMAL YOJANA • ₹20,000 SAHAYATA • ₹5-10 LAKH BINA BYAAJ LOAN</span>
			</div>
		</div>
	);
};

export const Kamal = () => {
	const T = useCurrentFrame();
	return (
		<AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 35%, #262c42 0%, #181b26 55%, #101219 100%)'}}>
			<style>{css}</style>
			{LINES.map((l, i) => {
				const from = Math.round(l.start * FPS);
				const to = i === LINES.length - 1 ? KAMAL_FRAMES : Math.round(LINES[i + 1].start * FPS) + TR;
				return <Sequence key={i} from={from} durationInFrames={to - from} layout="none"><AbsoluteFill><BeatView l={l} idx={i} /></AbsoluteFill></Sequence>;
			})}
			<Anchor />
			<LowerThird />
			<div style={{position: 'absolute', top: 0, left: 0, height: 8, width: `${(T / KAMAL_FRAMES) * 100}%`, background: COL.red}} />
		</AbsoluteFill>
	);
};
