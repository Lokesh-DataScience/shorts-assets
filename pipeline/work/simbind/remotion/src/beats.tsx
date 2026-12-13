import React from 'react';
import {RoundedBox} from '@react-three/drei';
import {COL, T3, Sim, Bubble, Phone, Lock, Globe, Calendar, Doc, Laptop, QR, Clock, Warn, Shield, Check, Cross, Btn, Tile, Envelope, Bar, Arrow, Person, Plane, Chain, Mat} from './lib3d';

export type Ctx = {v?: boolean; f: number; fps: number; dur: number; sp: (d?: number, damping?: number) => number; kw: (w: string) => number; lin: (a: number, b: number, from?: number, to?: number) => number};
export type Beat = {
	three?: React.ReactNode; head?: string; headAt?: number; headCol?: string; headFg?: string;
	sub?: string; subAt?: number; subCol?: string; subFg?: string; subTop?: number; html?: React.ReactNode;
	stamp?: string; stampAt?: number; stampCol?: string; stampX?: number; stampY?: number; src?: string;
	rig?: Record<string, any>; tint?: string;
};

const fl = (f: number, a = 0.12, sp = 30, ph = 0) => Math.sin(f / sp + ph) * a;
const W = '#fff';

const chapter = (n: number, title: string, color: string) => (c: Ctx): Beat => {
	const s = c.sp(2, 11);
	return {
		three: (
			<group>
				<group position={[0, 0.55 + fl(c.f, 0.08), 0]} rotation={[0, (1 - s) * Math.PI * 1.2 + fl(c.f, 0.15, 40), 0]} scale={s}>
					<RoundedBox args={[7.8, 2.0, 0.4]} radius={0.3} smoothness={4}><Mat color={color} emissive={0.18} /></RoundedBox>
					<group position={[0, 0, 0.3]}><T3 text={`CHAPTER ${n}`} size={0.66} color={W} depth={0.15} /></group>
				</group>
			</group>
		),
		html: (
			<div style={{position: 'absolute', top: 760, left: 0, right: 0, textAlign: 'center', fontFamily: 'Baloo', fontSize: 96, color: '#fff', opacity: c.sp(14), transform: `translateY(${(1 - c.sp(14)) * 60}px)`, textShadow: '0 10px 0 rgba(0,0,0,0.4)'}}>{title}</div>
		),
		rig: {z0: 9.5, z1: 8.2}, tint: color,
	};
};

const scamBubbles = ['MAIN BANK SE BOL RAHA HOON', 'AAPKA PARCEL ATKA HAI', 'DIGITAL ARREST!'];
const apps = [['W', '#25D366', 'WhatsApp'], ['T', '#2AABEE', 'Telegram'], ['S', '#3A76F0', 'Signal'], ['S', '#E8C900', 'Snapchat'], ['S', '#FF7A00', 'ShareChat'], ['J', '#1B4BD2', 'JioChat'], ['J', '#E4405F', 'Josh'], ['A', '#7B3FE4', 'Arattai']];

export const BEATS: ((c: Ctx) => Beat)[] = [
	/* 0 hook */
	(c) => {
		const out = c.lin(c.kw('kya sim'), c.kw('kya sim') + 18);
		const x = c.lin(c.kw('aur app'), c.kw('aur app') + 8);
		return {
			three: (
				<group position={[c.v ? -0.4 : 0, (c.v ? 0.9 : -0.2) + fl(c.f), 0]} rotation={[0, fl(c.f, 0.25, 45), 0]} scale={c.sp(0)}>
					<Phone simOut={out} screen={x > 0.5 ? '#3a0f14' : '#0d2b20'}>
						<group position={[0, 0.6, 0]}><Bubble w={1.2} h={0.32} color="#DCF8C6" /></group>
						<group position={[-0.1, 0.1, 0]}><Bubble w={1.1} h={0.32} color="#fff" /></group>
						{x > 0 ? <group position={[0, -0.6, 0.1]} scale={x}><Cross s={0.8} /></group> : null}
					</Phone>
					<group position={c.v ? [1.75, 0.9, 0.4] : [2.9, 0.3, 0]} rotation={[0, -0.3, 0]} scale={c.sp(5) * (c.v ? 0.55 : 0.8)}><Calendar top="JAN" big="1" /></group>
				</group>
			),
			head: '1 JANUARY SE WHATSAPP BAND?', headCol: COL.red, headFg: W,
			sub: 'SIM NIKAALA... AUR APP BAND?', subAt: c.kw('kya sim'),
		};
	},
	/* 1 forwards */
	(c) => ({
		three: (
			<group>
				{Array.from({length: 7}, (_, i) => {
					const t = c.f - i * 6; const s = c.sp(i * 6);
					return <group key={i} position={[-4.5 + i * 1.5 + fl(t, 0.2, 20), 1.6 - (i % 3) * 1.2 + fl(t, 0.15, 25), -i * 0.3]} rotation={[0, 0, fl(t, 0.15, 30)]} scale={s}><Bubble w={2.2} h={0.55} color={i % 2 ? '#DCF8C6' : '#fff'} text="FORWARDED" /></group>;
				})}
			</group>
		),
		head: 'HAR GROUP MEIN YE MESSAGE', headCol: W,
	}),
	/* 2 Dec 10 */
	(c) => ({
		three: (
			<group position={[0, c.v ? 1.2 : 0, 0]} rotation={[0, fl(c.f, 0.3, 50), 0]} scale={c.sp(0)}>
				<Calendar top="DEC" big="10" color={COL.teal} />
			</group>
		),
		head: '10 DECEMBER: SARKAR NE RULE BADLA', headCol: COL.teal, headFg: W,
		stamp: 'BADA BADLAAV!', stampAt: c.kw('bada'), stampCol: COL.yel, stampX: 1480, stampY: 800,
	}),
	/* 3 agenda */
	(c) => {
		const qs = ['SIM BINDING KYA?', 'RULE KYUN?', 'KYA BADLA?', 'AAPKO KYA KARNA?'];
		const ws = ['sim binding', 'aaya kyun', 'kya badla', 'aapko kya'];
		const cols = [COL.yel, COL.red, COL.teal, COL.blue];
		return {
			three: (
				<group>
					{qs.map((q, i) => (
						<group key={i} position={[-3.3 + i * 2.2, 0.9 - i * 0.55 + fl(c.f, 0.08, 30, i), -0.2 * i]} rotation={[0, 0.25, fl(c.f, 0.05, 40, i)]} scale={c.sp(c.kw(ws[i]))}>
							<RoundedBox args={[2.0, 1.3, 0.15]} radius={0.12}><Mat color={cols[i]} emissive={0.15} /></RoundedBox>
							<group position={[0, 0.1, 0.1]}><T3 text={`${i + 1}`} size={0.55} color={i === 0 ? COL.ink : W} depth={0.08} /></group>
						</group>
					))}
				</group>
			),
			head: 'AAJ KA POORA HISAAB', headCol: COL.yel,
			html: (
				<div style={{position: 'absolute', top: 800, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 30}}>
					{qs.map((q, i) => <div key={i} style={{fontFamily: 'Baloo', fontSize: 34, color: '#fff', background: 'rgba(0,0,0,0.5)', padding: '6px 16px 0', borderRadius: 10, opacity: c.sp(c.kw(ws[i]))}}>{q}</div>)}
				</div>
			),
		};
	},
	/* 4 subscribe */
	(c) => ({
		three: (
			<group position={[0, 0.2 + fl(c.f, 0.1), 0]} scale={c.sp(c.kw('subscribe') - 6) * (1 + 0.04 * Math.sin(c.f / 4))}>
				<group position={c.v ? [0, 0.8, 0] : [-2.1, 0, 0]}><Btn label="SUBSCRIBE" color={COL.red} w={4} /></group>
				<group position={c.v ? [0, -0.7, 0] : [2.4, 0, 0]}><Btn label="FOLLOW" color={COL.blue} w={3} /></group>
			</group>
		),
		head: 'HAR KHABAR KA POORA HISAAB', headCol: W,
	}),
	/* 5 */ chapter(1, 'SIM BINDING KYA HAI?', COL.teal),
	/* 6 sim out, account still works */
	(c) => {
		const out = c.lin(c.kw('sim nikaal'), c.kw('sim nikaal') + 20);
		const ok = c.sp(c.kw('account chalta'));
		return {
			three: (
				<group rotation={[0, -0.25 + fl(c.f, 0.2, 50), 0]} scale={c.sp(0)}>
					<Phone simOut={out}>
						<group position={[0, 0.5, 0]}><T3 text="OTP" size={0.35} color={COL.yel} depth={0.04} /></group>
						<group position={[0, -0.5, 0.05]} scale={ok}><Check s={0.7} /></group>
					</Phone>
				</group>
			),
			head: 'ABHI: SIM NIKAALO, ACCOUNT CHALU', headCol: W,
			sub: 'EK BAAR OTP... PHIR KOI CHECK NAHI', subAt: c.kw('otp'),
		};
	},
	/* 7 number vs app drift apart */
	(c) => {
		const g = c.lin(c.kw('alag'), c.kw('alag') + 20, 0, 1);
		return {
			three: (
				<group scale={c.sp(0)}>
					<group position={[-1.1 - g * 1.6, fl(c.f, 0.1), 0]} rotation={[0, 0.3, 0]} scale={0.8}><Sim /></group>
					<group position={[1.1 + g * 1.6, fl(c.f, 0.1, 30, 2), 0]} rotation={[0, -0.3, 0]}><Tile color={COL.green} label="APP" /></group>
					<group position={[0, 0, 0]}><Chain n={5} gap={g * 1.2} /></group>
				</group>
			),
			head: 'NUMBER AUR APP... ALAG-ALAG', headCol: COL.yel,
		};
	},
	/* 8 lock & key */
	(c) => {
		const ins = c.lin(c.kw('taala'), c.kw('taala') + 25);
		return {
			three: (
				<group scale={c.sp(0)}>
					<group position={[1.4, -0.1, 0]} rotation={[0, -0.25, 0]}><Lock /></group>
					<group position={[-3.2 + ins * 2.6, -0.5, 0.45]} rotation={[0, 0, -Math.PI / 2]} scale={0.5}><Sim /></group>
				</group>
			),
			head: 'SIM BINDING = TAALA + CHAABI', headCol: COL.teal, headFg: W,
			sub: 'APP + ASLI ACTIVE SIM, EK SAATH', subAt: c.kw('active'),
		};
	},
	/* 9 key yes/no */
	(c) => {
		const t2 = c.kw('chaabi nahi');
		const open = c.lin(6, 20);
		const shut = c.lin(t2, t2 + 10);
		return {
			three: (
				<group scale={c.sp(0)}>
					<group position={[-2.3, 0.5, 0]} rotation={[0, 0.2, 0]}><Lock open={open} color={COL.green} /><group position={[0, -1.6, 0]}><T3 text="SIM HAI" size={0.32} color={COL.green} depth={0.05} /></group></group>
					<group position={[2.3, 0.5, 0]} rotation={[0, -0.2, 0]} scale={Math.max(0.01, shut)}><Lock color={COL.red} /><group position={[0, -1.6, 0]}><T3 text="SIM NAHI ?" size={0.32} color={COL.red} depth={0.05} /></group></group>
				</group>
			),
			head: 'CHAABI HAI TO TAALA KHULEGA', headCol: W,
		};
	},
	/* 10 eight apps */
	(c) => ({
		three: (
			<group position={[0, 0.2, 0]}>
				{apps.map(([l, col], i) => (
					<group key={i} position={[-3.15 + (i % 4) * 2.1, 0.75 - Math.floor(i / 4) * 1.6 + fl(c.f, 0.06, 25, i), 0]} rotation={[fl(c.f, 0.1, 35, i), fl(c.f, 0.2, 45, i), 0]} scale={c.sp(c.kw(apps[i][2].toLowerCase()) - 4)}>
						<Tile color={col} label={l} />
					</group>
				))}
			</group>
		),
		head: '8 APPS PE NIYAM', headCol: COL.yel,
		html: (
			<div style={{position: 'absolute', top: 880, left: 0, right: 0, textAlign: 'center', fontFamily: 'Mukta', fontSize: 34, color: '#dfe3f0'}}>WhatsApp • Telegram • Signal • Snapchat • ShareChat • JioChat • Josh • Arattai</div>
		),
	}),
	/* 11 */ chapter(2, 'SARKAR YE RULE KYUN LAAYI?', COL.red),
	/* 12 online fraud */
	(c) => ({
		three: (
			<group position={[0, 0.3, 0]}>
				<group position={[0, 0.9 + fl(c.f, 0.08), 0]} scale={c.sp(c.kw('online'))} rotation={[0, fl(c.f, 0.2, 40), 0]}><T3 text="ONLINE FRAUD" size={0.68} color={COL.red} depth={0.25} /></group>
				<group position={[0, -1.2, 0]} scale={c.sp(c.kw('online') + 6) * 0.8} rotation={[0, fl(c.f, 0.4, 30), 0]}><Warn /></group>
			</group>
		),
		tint: COL.red,
	}),
	/* 13 sim leaves, account runs */
	(c) => {
		const t = c.lin(c.kw('band ho'), c.kw('videsh') + 20);
		return {
			three: (
				<group scale={c.sp(0)}>
					<group position={[-2.4, 0, 0]} rotation={[0, 0.3, 0]}><Phone screen="#0d2b20"><group position={[0, 0.3, 0]}><Bubble w={1.2} h={0.35} text="HELLO" /></group><group position={[0, -0.5, 0.05]} scale={c.sp(c.kw('lekin account'))}><Check s={0.6} /></group></Phone></group>
					<group position={[-1.2 + t * 4.6, 0.6 + t * 1.2, -t * 2]} rotation={[0, t * 4, t]} scale={0.4}><Sim /></group>
					<group position={[3.4, 1.6, -2]} scale={c.sp(c.kw('videsh')) * 0.8}><Plane /></group>
				</group>
			),
			head: 'SIM BAND / VIDESH... ACCOUNT CHALU', headCol: COL.red, headFg: W,
			sub: 'SCAMMERS KA TAREEKA', subAt: c.kw('scammers'),
		};
	},
	/* 14 scam messages */
	(c) => ({
		three: (
			<group>
				<group position={[-4.2, -0.2, 0]} rotation={[0, 0.35, 0]} scale={c.sp(0) * 0.75}><Phone screen="#2a0d10" /></group>
				{scamBubbles.map((t, i) => (
					<group key={i} position={[1.0, 1.4 - i * 1.25 + fl(c.f, 0.06, 20, i), 0]} rotation={[0, -0.15, fl(c.f, 0.04, 30, i)]} scale={c.sp(c.kw(['main bank', 'parcel', 'digital'][i]) - 4)}>
						<Bubble w={5.8} h={0.85} color={i === 2 ? COL.red : '#fff'} text={t} tcol={i === 2 ? W : COL.ink} />
					</group>
				))}
			</group>
		),
		head: 'ISI ACCOUNT SE AATI HAI CALL', headCol: W,
		tint: COL.red,
	}),
	/* 15 globe arcs */
	(c) => ({
		three: (
			<group position={[0, -0.1, 0]} scale={c.sp(0)}>
				<Globe arcs={[[25, 55], [13, 104], [17, 96], [51, 0], [40, -95]]} prog={c.lin(c.kw('videsh'), c.kw('videsh') + 60)} sway={fl(c.f, 0.25, 60)} />
			</group>
		),
		head: '"SCAMMERS VIDESH MEIN, NUMBER INDIAN"', headCol: COL.yel,
		sub: 'TELECOM MINISTRY KA DAAVA', subAt: c.kw('telecom'),
		rig: {z0: 8.6, z1: 7.2},
	}),
	/* 16 idea: bind */
	(c) => {
		const off = c.lin(c.kw('sim band hote'), c.kw('sim band hote') + 12);
		return {
			three: (
				<group scale={c.sp(0)}>
					<group position={[-2.6, 0, 0]} rotation={[0, 0.3, 0]} scale={0.7}><Sim color={off > 0.5 ? '#777' : '#f2f2f2'} /></group>
					<group position={[0, 0, 0]}><Chain n={5} color={COL.yel} /></group>
					<group position={[2.6, 0, 0]} rotation={[0, -0.3, 0]}><Tile color={off > 0.5 ? '#555a66' : COL.green} label="APP" /></group>
					{off > 0 ? <group position={[2.6, 0, 0.5]} scale={off}><Cross s={0.9} /></group> : null}
				</group>
			),
			head: 'SIM BAND = ACCOUNT BHI BAND', headCol: COL.teal, headFg: W,
			sub: 'SARKAR KA IDEA', subAt: 4,
		};
	},
	/* 17 */ chapter(3, 'ASLI RULE KITNA SAKHT THA?', COL.orange),
	/* 18 DoT doc */
	(c) => ({
		three: (
			<group rotation={[0, 0.25 + fl(c.f, 0.15, 50), 0]} scale={c.sp(0)}>
				<Doc title="DoT DIRECTIONS" sub="28 NOV 2025" color={COL.blue} />
			</group>
		),
		head: '28 NOVEMBER 2025: DoT KE DIRECTIONS', headCol: W,
		sub: 'TELECOM CYBER SECURITY RULES', subAt: c.kw('telecom cyber'), subCol: COL.blue, subFg: W,
	}),
	/* 19 rule 1 */
	(c) => ({
		three: (
			<group rotation={[0, -0.2 + fl(c.f, 0.15, 45), 0]} scale={c.sp(0)}>
				<Phone screen="#3a0f14"><group position={[0, 0, 0.05]} scale={c.sp(c.kw('kaam nahi'))}><Cross s={1.1} /></group></Phone>
				<group position={[2.3, 0.8, 0]} scale={c.sp(c.kw('sim nahi')) * 0.4}><Sim color="#777" /></group>
			</group>
		),
		head: 'RULE 1: SIM NAHI, TO APP NAHI', headCol: COL.red, headFg: W,
	}),
	/* 20 rule 2 web logout */
	(c) => ({
		three: (
			<group scale={c.sp(0)}>
				<group position={[-1.2, -0.2, 0]} rotation={[0.1, 0.3, 0]}><Laptop><group scale={c.sp(c.kw('qr'))}><QR size={1.3} /></group></Laptop></group>
				<group position={[2.7, 1.0, 0.5]} rotation={[0, -0.3, 0]} scale={c.sp(c.kw('chhe')) * 0.8}><Clock t={c.f / 90} /></group>
				<group position={[2.7, -0.7, 0.5]} scale={c.sp(c.kw('chhe') + 4)}><T3 text="6 GHANTE" size={0.4} color={COL.yel} depth={0.08} /></group>
			</group>
		),
		head: 'RULE 2: WEB/DESKTOP HAR 6 GHANTE LOGOUT', headCol: COL.red, headFg: W,
	}),
	/* 21 timeline 90 days -> 31 Dec 2026 */
	(c) => {
		const p = c.lin(6, c.kw('31') + 10);
		return {
			three: (
				<group position={[0, -0.2, 0]}>
					<mesh position={[-3.5 + p * 3.5, 0, 0]}><boxGeometry args={[p * 7, 0.12, 0.12]} /><Mat color={W} /></mesh>
					<group position={[-3.5, 0, 0]} scale={c.sp(c.kw('90'))}><mesh><sphereGeometry args={[0.25, 24, 24]} /><Mat color={COL.yel} /></mesh><group position={[0, 1.0, 0]}><T3 text="90 DIN" size={0.5} color={COL.yel} /></group></group>
					<group position={[3.5, 0, 0]} scale={c.sp(c.kw('31'))}><mesh><sphereGeometry args={[0.3, 24, 24]} /><Mat color={COL.red} /></mesh><group position={[0, 1.2, 0]} rotation={[0, -0.2, 0]} scale={0.6}><Calendar top="DEC 2026" big="31" /></group></group>
					<group position={[0, 0.5, 0]} scale={c.sp(c.kw('badhakar'))}><Arrow len={2.2} /></group>
				</group>
			),
			head: 'DEADLINE: 90 DIN SE 31 DEC 2026 TAK', headCol: W,
			stamp: 'EXTEND', stampAt: c.kw('badhakar'), stampCol: COL.yel, stampX: 960, stampY: 820,
		};
	},
	/* 22 who suffers */
	(c) => {
		const items: [string, number][] = [['DUAL SIM', c.kw('dual')], ['VIDESH YATRA', c.kw('videsh')], ['TABLET + LAPTOP', c.kw('tablet')]];
		return {
			three: (
				<group>
					<group position={[-3.6, 0.1 + fl(c.f, 0.1), 0]} rotation={[0, 0.4, 0]} scale={c.sp(items[0][1]) * 0.6}><group position={[-0.6, 0, 0]}><Phone /></group><group position={[1.2, 0, -0.3]}><Sim /></group></group>
					<group position={[0, 0.4 + fl(c.f, 0.1, 30, 1), 0]} scale={c.sp(items[1][1])}><Plane /></group>
					<group position={[3.6, -0.2 + fl(c.f, 0.1, 30, 2), 0]} rotation={[0.1, -0.4, 0]} scale={c.sp(items[2][1]) * 0.6}><Laptop /></group>
				</group>
			),
			head: 'SABKI MUSHKIL', headCol: COL.red, headFg: W,
			html: (
				<div style={{position: 'absolute', top: 820, left: 0, right: 0, display: 'flex', justifyContent: 'space-around', padding: '0 180px'}}>
					{items.map(([t, at]) => <div key={t} style={{fontFamily: 'Baloo', fontSize: 40, color: '#fff', background: 'rgba(0,0,0,0.5)', padding: '6px 20px 0', borderRadius: 12, opacity: c.sp(at + 4)}}>{t}</div>)}
				</div>
			),
		};
	},
	/* 23 50 crore */
	(c) => {
		const v = Math.round(50 * c.lin(c.kw('50'), c.kw('50') + 25));
		return {
			three: (
				<group position={[0, 0.3 + fl(c.f, 0.08), 0]} rotation={[0, fl(c.f, 0.2, 50), 0]} scale={c.sp(c.kw('50') - 4)}>
					<T3 text={`${v} CRORE+`} size={0.85} color={COL.green} depth={0.3} />
				</group>
			),
			head: 'WHATSAPP: "YE PRACTICAL NAHI"', headCol: W,
			sub: 'BHARAT = WHATSAPP KA SABSE BADA MARKET', subAt: c.kw('duniya'), subCol: COL.green, subFg: W, subTop: 860,
			src: 'Source: Reuters',
		};
	},
	/* 24 3-4% proposal rejected */
	(c) => {
		const g = c.lin(c.kw('high-risk'), c.kw('high-risk') + 25);
		return {
			three: (
				<group position={[0, -1.0, 0]} rotation={[0, 0.25, 0]}>
					<group position={[-1.9, 0, 0]}><Bar h={1.6 * g} color={COL.grey} /><group position={[0, 1.6 * g + 0.45, 0]} scale={g}><T3 text="SAB USERS: 100%" size={0.34} color={W} /></group></group>
					<group position={[1.9, 0, 0]}><Bar h={0.12 + 0.0 * g} color={COL.green} /><group position={[0, 0.7, 0]} scale={g}><T3 text="HIGH-RISK: 3-4%" size={0.34} color={COL.green} /></group></group>
				</group>
			),
			head: 'WHATSAPP KA PRASTAAV: SIRF 3-4% PE', headCol: COL.green, headFg: W,
			stamp: 'THUKRAYA', stampAt: c.kw('thukra'), stampX: 1380, stampY: 560,
			sub: 'HOME MINISTRY WALI COMMITTEE NE', subAt: c.kw('home'), subTop: 268, subCol: COL.red, subFg: '#fff',
			src: 'Source: Reuters',
		};
	},
	/* 25 like */
	(c) => ({
		three: (
			<group position={[0, 0.2 + fl(c.f, 0.1), 0]} scale={c.sp(c.kw('like') - 6) * (1 + 0.05 * Math.sin(c.f / 4))}>
				<Btn label="LIKE" color={COL.blue} w={3.4} h={1.3} />
			</group>
		),
		head: 'KAAM KI JAANKARI? LIKE KARO', headCol: W,
	}),
	/* 26 */ chapter(4, '10 DECEMBER KA BADA MOD', COL.purple),
	/* 27 letter */
	(c) => ({
		three: (
			<group position={[0, fl(c.f, 0.1), 0]} rotation={[0.1, fl(c.f, 0.3, 40), 0]} scale={c.sp(0)}>
				<Envelope open={c.lin(c.kw('chitthi'), c.kw('chitthi') + 15)} />
				<group position={[2.4, 1.3, 0]} scale={0.6}><Calendar top="DEC" big="10" color={COL.purple} /></group>
			</group>
		),
		head: 'TELECOM MINISTRY KI CHITTHI', headCol: COL.purple, headFg: W,
		src: 'Source: Reuters',
	}),
	/* 28 condition removed */
	(c) => {
		const cut = c.kw('hata');
		return {
			three: (
				<group scale={c.sp(0)}>
					<group position={c.v ? [-0.5, 1.0, 0] : [-1.6, 0, 0]} rotation={[0, 0.25, 0]}><Phone simOut={0.8} screen="#3a0f14" /></group>
					{c.v ? null : <group position={[1.6, 0, 0.3]}><Arrow len={1.6} color={COL.red} /></group>}
					<group position={c.v ? [1.5, -0.2, 0.8] : [3.6, 0, 0]} scale={c.sp(cut)}><Check s={c.v ? 0.8 : 1.3} /></group>
					{c.f > cut ? <group position={c.v ? [-0.5, 1.0, 0.6] : [-1.6, 0, 0.6]} scale={c.sp(cut)}><Cross s={2.2} color={COL.yel} /></group> : null}
				</group>
			),
			head: '"SIM NIKALA = APP BAND" WALI SHART', headCol: W,
			stamp: 'HATAYI GAYI', stampAt: c.kw('hata'), stampCol: COL.green, stampY: 760,
		};
	},
	/* 29 graded stairs */
	(c) => {
		const p = c.lin(c.kw('dheere'), c.kw('graded') + 20);
		return {
			three: (
				<group position={[-0.3, -2.0, 0]} rotation={[0, 0.5, 0]} scale={0.85}>
					{[0, 1, 2, 3].map((i) => <group key={i} position={[-2.4 + i * 1.6, 0, 0]} scale={c.sp(i * 5)}><mesh position={[0, (i + 1) * 0.35, 0]}><boxGeometry args={[1.6, (i + 1) * 0.7, 1.6]} /><Mat color={[COL.teal, COL.blue, COL.purple, COL.yel][i]} emissive={0.15} /></mesh></group>)}
					<group position={[-2.4 + p * 4.8, 0.7 + p * 2.1 + 0.9, 0]} scale={0.7}><Person color={COL.orange} /></group>
				</group>
			),
			head: 'EK SAATH NAHI: "GRADED" TAREEKA', headCol: COL.teal, headFg: W,
		};
	},
	/* 30 existing users keep account */
	(c) => ({
		three: (
			<group scale={c.sp(0)}>
				<group position={c.v ? [-0.6, 1.0, 0] : [-1.8, 0, 0]} rotation={[0, 0.3, 0]}><Phone simOut={0.9}><group position={[0, 0.3, 0]}><Bubble w={1.2} h={0.35} text="CHALU" /></group><group position={[0, -0.6, 0.05]} scale={c.sp(c.kw('chalaate'))}><Check s={0.7} /></group></Phone></group>
				<group position={c.v ? [1.65, 2.1, 0.3] : [2.2, 0.2, 0]} rotation={[0, -0.3, 0]} scale={c.v ? 0.42 : 0.8}><Calendar top="DEC 2026" big="31" color={COL.teal} /></group>
			</group>
		),
		head: '31 DEC TAK KE USERS: ACCOUNT CHALTA RAHEGA', headCol: COL.green, headFg: W,
		sub: 'REGISTERED SIM PHONE MEIN NA HO, TAB BHI', subAt: c.kw('chahe'), subTop: 870,
		src: 'Source: Reuters',
	}),
	/* 31 auto link */
	(c) => {
		const g = 1 - c.lin(c.kw('apne-aap'), c.kw('apne-aap') + 25);
		return {
			three: (
				<group scale={c.sp(0)}>
					<group position={[-2.6 - g * 0.8, 0, 0]} rotation={[0, 0.3, 0]} scale={0.7}><Sim /></group>
					<Chain n={5} gap={g * 1.0} color={COL.teal} />
					<group position={[2.6 + g * 0.8, 0, 0]} rotation={[0, -0.3, 0]}><Tile color={COL.green} label="APP" /></group>
				</group>
			),
			head: 'AUTO-LINK + APP KI GUIDANCE', headCol: COL.teal, headFg: W,
		};
	},
	/* 32 alerts & warnings */
	(c) => ({
		three: (
			<group scale={c.sp(0)}>
				<group position={[-1.6, -0.1, 0]} rotation={[0, 0.3, 0]}><Phone><group position={[0, 0.2, 0.1]} scale={c.sp(c.kw('alert')) * 0.45}><Warn /></group></Phone></group>
				<group position={[2.2, 0.8, 0.4]} scale={c.sp(c.kw('warning'))}><Bubble w={3.2} h={0.7} color={COL.yel} text="SIM-LINKED NAHI" /></group>
				<group position={[2.2, -0.4, 0.4]} scale={c.sp(c.kw('alert'))}><Bubble w={3.2} h={0.7} color={COL.orange} text="BINDING ADHOORI" tcol={W} /></group>
			</group>
		),
		head: 'ALERT AUR WARNING MILEGI', headCol: COL.yel,
	}),
	/* 33 phased path */
	(c) => {
		const steps: [string, string, string][] = [['CHECK', COL.teal, 'pehle check'], ['GUIDANCE', COL.blue, 'guidance'], ['MADAD', COL.purple, 'madad'], ['RESTRICTION', COL.red, 'restriction']];
		return {
			three: (
				<group position={[0, -0.4, 0]}>
					{steps.map(([t, col, w], i) => (
						<group key={t} position={[-3.75 + i * 2.5, fl(c.f, 0.06, 25, i), 0]} scale={c.sp(c.kw(w) - 3)}>
							<RoundedBox args={[2.2, 1.0, 0.3]} radius={0.2}><Mat color={col} emissive={0.15} /></RoundedBox>
							<group position={[0, 0, 0.2]}><T3 text={t} size={t.length > 8 ? 0.19 : 0.3} color={W} depth={0.05} /></group>
						</group>
					))}
					<group position={[0, 1.6, 0]} scale={c.sp(c.kw('1 january'))}><T3 text="1 JAN 2027 SE" size={0.5} color={COL.yel} /></group>
				</group>
			),
			head: 'PHASED AUR "NON-INTRUSIVE"', headCol: W,
			sub: 'RESTRICTION SABSE AAKHIR MEIN', subAt: c.kw('restriction'), subCol: COL.red, subFg: W, subTop: 860,
			src: 'Source: Telecom Ministry (via reports)',
		};
	},
	/* 34 */ chapter(5, 'AAP PE KYA ASAR?', COL.green),
	/* 35 old users relax */
	(c) => ({
		three: (
			<group scale={c.sp(0)}>
				<group position={c.v ? [-0.4, 0.9, 0] : [-1.8, 0, 0]} rotation={[0, 0.4 + fl(c.f, 0.2, 40), 0]}><Shield /></group>
				<group position={c.v ? [1.7, 2.3, 0.2] : [2, 0, 0]} rotation={[0, -0.3, 0]} scale={c.v ? 0.42 : 0.8}><Calendar top="JAN" big="1" color={COL.green} /></group>
			</group>
		),
		head: 'PURANE USERS: GHABRAO MAT', headCol: COL.green, headFg: W,
		sub: '1 JANUARY KO WHATSAPP ACHAANAK BAND NAHI', subAt: c.kw('1 january'), subTop: 860,
	}),
	/* 36 new accounts */
	(c) => ({
		three: (
			<group scale={c.sp(0)}>
				<group position={c.v ? [-0.8, 1.1, 0] : [-1.6, 0, 0]} rotation={[0, 0.3, 0]}><Phone><group position={[0, 0.2, 0]}><T3 text="NEW" size={0.4} color={COL.yel} depth={0.05} /></group></Phone></group>
				<group position={[(c.v ? -0.8 : -1.6) + 2.6 - c.lin(c.kw('sirf'), c.kw('sirf') + 15) * 2.0, (c.v ? 2.0 : 0.9), 0.3]} rotation={[0, 0, -Math.PI / 2]} scale={0.32}><Sim /></group>
				<group position={c.v ? [0.3, -1.05, 0.8] : [2.6, 0.2, 0]} scale={c.sp(c.kw('sim binding')) * (c.v ? 0.8 : 1.0)}><T3 text="SIM ZAROORI" size={0.45} color={COL.yel} /></group>
			</group>
		),
		head: 'NAYE ACCOUNT: 1 JAN 2027 SE SIM BINDING', headCol: W,
		src: 'Source: news reports',
	}),
	/* 37 three tasks */
	(c) => ({
		three: (
			<group position={[0, 0.1 + fl(c.f, 0.1), 0]} rotation={[0, fl(c.f, 0.35, 30), 0]} scale={c.sp(0, 9)}>
				<T3 text="3" size={2.6} color={COL.yel} depth={0.6} />
			</group>
		),
		head: 'ABHI YE 3 KAAM KAR LO', headCol: COL.yel,
	}),
	/* 38 task 1 */
	(c) => ({
		three: (
			<group scale={c.sp(0)}>
				<group position={[-1.8, 0, 0]} rotation={[0, 0.4 + fl(c.f, 0.25, 40), 0]}><Sim /></group>
				<group position={[1.8, 0, 0]} scale={c.sp(c.kw('recharge'))}><T3 text="RECHARGE" size={0.5} color={COL.green} /><group position={[0, -1.0, 0]}><Check s={0.8} /></group></group>
			</group>
		),
		head: '1. WHATSAPP WALA SIM ACTIVE RAKHO', headCol: COL.green, headFg: W,
	}),
	/* 39 task 2 change number */
	(c) => ({
		three: (
			<group scale={c.sp(0)}>
				<group position={[-3, 0, 0]} rotation={[0, 0.3, 0]} scale={0.6}><Sim color="#777" /></group>
				<group position={[-1.2, 0, 0]} scale={c.sp(c.kw('change'))}><Arrow len={2.4} color={COL.yel} /></group>
				<group position={[2.6, 0, 0]} rotation={[0, -0.3, 0]} scale={c.sp(c.kw('naye')) * 0.6}><Sim /></group>
			</group>
		),
		head: '2. NUMBER BADLA? "CHANGE NUMBER" KARO', headCol: COL.blue, headFg: W, headAt: 3,
		sub: 'APP KE SETTINGS > ACCOUNT > CHANGE NUMBER', subAt: c.kw('change'), subTop: 860,
	}),
	/* 40 task 3 no fake forwards */
	(c) => ({
		three: (
			<group scale={c.sp(0)}>
				<group position={[0, 0.2, 0]}><Bubble w={7.2} h={1.0} color="#fff" text='"KAL SE WHATSAPP BAND!"' /></group>
				<group position={[0, 0.2, 0.3]} scale={c.sp(c.kw('mat bhejo'))}><Cross s={1.8} /></group>
			</group>
		),
		head: '3. FAKE FORWARD MAT BHEJO', headCol: COL.red, headFg: W,
		sub: 'PEHLE OFFICIAL KHABAR CHECK KARO', subAt: c.kw('pehle'), subTop: 860,
	}),
	/* 41 unclear */
	(c) => ({
		three: (
			<group>
				{[[-3.4, 0.6], [3.4, 0.4], [0, 1.4]].map(([x, y], i) => (
					<group key={i} position={[x, y + fl(c.f, 0.15, 20, i), -1]} rotation={[0, fl(c.f, 0.6, 30, i), 0]} scale={c.sp(i * 8)}><T3 text="?" size={1.4} color={i === 2 ? COL.yel : COL.grey} depth={0.3} /></group>
				))}
				<group position={[-1.5, -0.6, 0.5]} rotation={[0, 0.3, 0]} scale={c.sp(c.kw('web')) * 0.45}><Laptop><QR size={1.2} /></Laptop></group>
				<group position={[1.8, -0.5, 0.5]} rotation={[0, -0.3, 0]} scale={c.sp(c.kw('esim')) * 0.45}><Sim /></group>
			</group>
		),
		head: 'ABHI SAAF NAHI', headCol: COL.grey, headFg: W,
		html: (
			<div style={{position: 'absolute', top: 820, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 40}}>
				{[['WEB 6 GHANTE LOGOUT?', 'web'], ['eSIM / DUAL SIM CHECK?', 'esim']].map(([t, w]) => <div key={t} style={{fontFamily: 'Baloo', fontSize: 40, color: '#fff', background: 'rgba(0,0,0,0.5)', padding: '6px 20px 0', borderRadius: 12, opacity: c.sp(c.kw(w) + 4)}}>{t}</div>)}
			</div>
		),
	}),
	/* 42 summary */
	(c) => ({
		three: (
			<group scale={c.sp(0)}>
				<group position={[-2.2, 0.2, 0]} rotation={[0, 0.3 + fl(c.f, 0.2, 40), 0]}><Lock open={c.lin(c.kw('naram'), c.kw('naram') + 20) * 0.6} color={COL.teal} /></group>
				<group position={[2.2, 0.4, 0]} scale={c.sp(c.kw('naram'))}><T3 text="NARAM" size={0.6} color={COL.green} /><group position={[0, -0.9, 0]}><T3 text="+ DHEERE" size={0.45} color={COL.yel} /></group></group>
			</group>
		),
		head: 'RULE KHATAM NAHI HUA...', headCol: W,
		sub: '...BAS NARAM AUR DHEERE-DHEERE', subAt: c.kw('bas'), subCol: COL.green, subFg: W,
	}),
	/* 43 comment */
	(c) => ({
		three: (
			<group position={[0, -0.1, 0]}>
				<group position={c.v ? [0, 2.2, 0] : [-2.8, 1.0, 0]} scale={c.sp(c.kw('sahi'))} rotation={[0, 0.3, 0]}><Btn label="SAHI KADAM" color={COL.green} w={3.8} /></group>
				<group position={c.v ? [0, 0.8, 0] : [2.8, 1.0, 0]} scale={c.sp(c.kw('pareshaani'))} rotation={[0, -0.3, 0]}><Btn label="PARESHAANI" color={COL.red} w={3.8} /></group>
				<group position={[0, (c.v ? -0.65 : -0.6) + fl(c.f, 0.08), 0.5]} scale={c.sp(c.kw('comment') - 6) * (1 + 0.04 * Math.sin(c.f / 4))}><Btn label="COMMENT KARO" color={COL.orange} w={c.v ? 4.0 : 4.6} /></group>
			</group>
		),
		head: 'AAPKI RAAY?', headCol: COL.yel,
	}),
	/* 44 end card */
	(c) => ({
		three: (
			<group position={[0, 0.5 + fl(c.f, 0.08), 0]} rotation={[0, fl(c.f, 0.25, 50), 0]} scale={c.sp(0)}>
				<T3 text="KHABAR KA HISAB" size={0.55} color={COL.yel} depth={0.25} />
			</group>
		),
		html: <div style={{position: 'absolute', top: 760, left: 0, right: 0, textAlign: 'center', fontFamily: 'Baloo', fontSize: 52, color: '#fff', opacity: c.sp(10)}}>SUBSCRIBE • LIKE • COMMENT</div>,
		rig: {z0: 9, z1: 8},
	}),
];
