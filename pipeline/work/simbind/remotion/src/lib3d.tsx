import React, {useMemo} from 'react';
import * as THREE from 'three';
import {RoundedBox, Text3D, Center} from '@react-three/drei';
import {useThree} from '@react-three/fiber';
import {useCurrentFrame, interpolate, Easing} from 'remotion';
import fontData from './font.json';

export const COL = {
	bg: '#181b26', yel: '#FFDD00', red: '#FF5252', teal: '#00BFA5', green: '#25D366', blue: '#2F7BFF',
	white: '#ffffff', ink: '#191919', orange: '#FF8C28', grey: '#7a8096', purple: '#8E6CFF', dark: '#20232e',
};

export const Mat = ({color, metal = 0.25, rough = 0.4, emissive = 0}: {color: string; metal?: number; rough?: number; emissive?: number}) => (
	<meshStandardMaterial color={color} metalness={metal} roughness={rough} emissive={color} emissiveIntensity={emissive} />
);

export const T3 = ({text, size = 0.6, color = '#fff', depth = 0.15, emissive = 0.15}: {text: string; size?: number; color?: string; depth?: number; emissive?: number}) => (
	<Center>
		<Text3D font={fontData as any} size={size} height={depth} curveSegments={5} bevelEnabled bevelSize={size * 0.025} bevelThickness={size * 0.04} bevelSegments={2}>
			{text}
			<Mat color={color} metal={0.3} rough={0.3} emissive={emissive} />
		</Text3D>
	</Center>
);

/* camera: fly in on entry, then slow push + orbit */
export const Rig = ({dur, z0 = 9, z1 = 7.6, orbit = 0.7, y = 0.4, look = [0, 0.55, 0], zMul = 1}: {dur: number; z0?: number; z1?: number; orbit?: number; y?: number; look?: number[]; zMul?: number}) => {
	const f = useCurrentFrame();
	const {camera} = useThree();
	const fly = interpolate(f, [0, 18], [1, 0], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
	const push = interpolate(f, [0, Math.max(dur, 30)], [z0, z1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin)});
	const ang = orbit * 0.12 * Math.sin(f / 70) + fly * 0.35;
	const z = (push + fly * 6) * zMul;
	camera.position.set(Math.sin(ang) * z + look[0], y + fly * 1.2 + 0.15 * Math.sin(f / 55), Math.cos(ang) * z + look[2]);
	camera.lookAt(look[0], look[1], look[2]);
	return null;
};

export const Lights = ({tint = COL.teal}: {tint?: string}) => (
	<>
		<ambientLight intensity={0.55} />
		<directionalLight position={[4, 6, 6]} intensity={1.6} />
		<pointLight position={[-6, 2, 3]} intensity={30} color={tint} />
		<pointLight position={[6, -2, 4]} intensity={20} color={COL.yel} />
	</>
);

/* drifting particles + floor grid for depth */
export const Atmos = ({seed = 1}: {seed?: number}) => {
	const f = useCurrentFrame();
	const pts = useMemo(() => {
		let s = seed * 9301 + 49297;
		const r = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
		return Array.from({length: 36}, () => [r() * 22 - 11, r() * 12 - 5, -r() * 14 - 2, r() * 0.06 + 0.02, r()]);
	}, [seed]);
	return (
		<>
			<fog attach="fog" args={[COL.bg, 9, 26]} />
			<gridHelper args={[60, 60, '#2e3654', '#232a40']} position={[0, -2.8, 0]} />
			{pts.map(([x, y, z, sz, ph], i) => (
				<mesh key={i} position={[x + Math.sin(f / 80 + ph * 6) * 0.4, y + ((f / 200 + ph * 3) % 3) - 1.5, z]}>
					<sphereGeometry args={[sz, 8, 8]} />
					<meshBasicMaterial color={i % 3 ? COL.teal : COL.yel} transparent opacity={0.55} />
				</mesh>
			))}
		</>
	);
};

const simShape = (() => {
	const s = new THREE.Shape();
	const w = 1.5, h = 2.0, c = 0.45;
	s.moveTo(-w / 2, -h / 2); s.lineTo(w / 2, -h / 2); s.lineTo(w / 2, h / 2 - c); s.lineTo(w / 2 - c, h / 2); s.lineTo(-w / 2, h / 2); s.closePath();
	return s;
})();
export const Sim = ({color = '#f2f2f2'}: {color?: string}) => (
	<group>
		<mesh position={[0, 0, -0.04]}>
			<extrudeGeometry args={[simShape, {depth: 0.08, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.02, bevelSegments: 2}]} />
			<Mat color={color} rough={0.5} />
		</mesh>
		<RoundedBox args={[0.8, 0.65, 0.06]} radius={0.06} position={[0, -0.15, 0.08]}>
			<Mat color="#d4a72c" metal={0.9} rough={0.25} />
		</RoundedBox>
		<group position={[0, 0.62, 0.07]}><T3 text="SIM" size={0.24} color={COL.ink} depth={0.03} emissive={0} /></group>
	</group>
);

export const Bubble = ({w = 1.2, h = 0.4, color = '#DCF8C6', text, tcol = COL.ink}: {w?: number; h?: number; color?: string; text?: string; tcol?: string}) => (
	<group>
		<RoundedBox args={[w, h, 0.07]} radius={0.08}><Mat color={color} rough={0.5} emissive={0.12} /></RoundedBox>
		{text ? <group position={[0, 0, 0.06]}><T3 text={text} size={Math.min(h * 0.38, (w * 0.88) / (text.length * 0.66))} color={tcol} depth={0.02} emissive={0} /></group> : null}
	</group>
);

/* phone with a screen; children are placed on the screen */
export const Phone = ({screen = '#0d2b20', children, simOut = -1, glow = 0.55}: {screen?: string; children?: React.ReactNode; simOut?: number; glow?: number}) => (
	<group>
		<RoundedBox args={[1.8, 3.5, 0.22]} radius={0.2} smoothness={4}><Mat color="#262a37" metal={0.6} rough={0.3} /></RoundedBox>
		<mesh position={[0, 0, 0.115]}><planeGeometry args={[1.58, 3.2]} /><meshStandardMaterial color={screen} emissive={screen} emissiveIntensity={glow} /></mesh>
		<mesh position={[0, 1.48, 0.12]}><boxGeometry args={[0.4, 0.07, 0.01]} /><meshBasicMaterial color="#0b0d12" /></mesh>
		<group position={[0, 0, 0.14]}>{children}</group>
		{simOut >= 0 ? <group position={[0.55 + simOut * 1.9, 1.0, 0]} rotation={[0, 0, -Math.PI / 2]} scale={0.32}><Sim /></group> : null}
	</group>
);

export const Lock = ({open = 0, color = COL.yel}: {open?: number; color?: string}) => (
	<group>
		<RoundedBox args={[1.7, 1.4, 0.55]} radius={0.14} position={[0, -0.45, 0]}><Mat color={color} metal={0.5} rough={0.3} /></RoundedBox>
		<group position={[0, open * 0.55, 0]}>
			<mesh position={[0, 0.3, 0]}><torusGeometry args={[0.52, 0.13, 16, 40, Math.PI]} /><Mat color="#c9ced8" metal={0.9} rough={0.2} /></mesh>
			<mesh position={[-0.52, 0.12, 0]}><cylinderGeometry args={[0.13, 0.13, 0.4, 16]} /><Mat color="#c9ced8" metal={0.9} rough={0.2} /></mesh>
			<mesh position={[0.52, 0.12, 0]}><cylinderGeometry args={[0.13, 0.13, 0.4, 16]} /><Mat color="#c9ced8" metal={0.9} rough={0.2} /></mesh>
		</group>
		<mesh position={[0, -0.4, 0.28]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.14, 0.14, 0.04, 24]} /><meshBasicMaterial color="#111" /></mesh>
		<mesh position={[0, -0.62, 0.28]}><boxGeometry args={[0.1, 0.3, 0.04]} /><meshBasicMaterial color="#111" /></mesh>
	</group>
);

const ll = (lat: number, lon: number, r: number) => {
	const phi = (90 - lat) * Math.PI / 180, th = (lon + 180) * Math.PI / 180;
	return new THREE.Vector3(-r * Math.sin(phi) * Math.cos(th), r * Math.cos(phi), r * Math.sin(phi) * Math.sin(th));
};
export const Globe = ({arcs = [] as number[][], prog = 1, sway = 0}: {arcs?: number[][]; prog?: number; sway?: number}) => {
	const R = 1.9;
	const ind = ll(22, 79, R);
	const rot = -Math.atan2(ind.x, ind.z) + sway;
	const tubes = useMemo(() => arcs.map(([la, lo]) => {
		const a = ll(la, lo, R), b = ind.clone();
		const m = a.clone().add(b).multiplyScalar(0.5).normalize().multiplyScalar(R * 1.45);
		return new THREE.QuadraticBezierCurve3(a, m, b);
	}), [arcs]);
	return (
		<group rotation={[0.38, rot, 0]}>
			<mesh><sphereGeometry args={[R, 48, 48]} /><Mat color="#123049" rough={0.8} /></mesh>
			<mesh><sphereGeometry args={[R * 1.01, 28, 18]} /><meshBasicMaterial color={COL.teal} wireframe transparent opacity={0.3} /></mesh>
			<mesh position={ind}><sphereGeometry args={[0.13, 16, 16]} /><meshBasicMaterial color={COL.yel} /></mesh>
			{tubes.map((c, i) => {
				const p = Math.max(0.02, Math.min(1, prog * 1.4 - i * 0.12));
				const pts = c.getPoints(40).slice(0, Math.max(2, Math.round(40 * p) + 1));
				const curve = new THREE.CatmullRomCurve3(pts);
				const a = c.getPoint(0);
				return (
					<group key={i}>
						<mesh><tubeGeometry args={[curve, 40, 0.03, 8, false]} /><meshBasicMaterial color={COL.red} /></mesh>
						<mesh position={a}><sphereGeometry args={[0.08, 12, 12]} /><meshBasicMaterial color={COL.red} /></mesh>
					</group>
				);
			})}
		</group>
	);
};

export const Calendar = ({top = 'DEC', big = '10', color = COL.red}: {top?: string; big?: string; color?: string}) => (
	<group>
		<RoundedBox args={[2.4, 2.6, 0.3]} radius={0.12}><Mat color="#f5f5f0" rough={0.6} /></RoundedBox>
		<RoundedBox args={[2.4, 0.75, 0.36]} radius={0.12} position={[0, 0.95, 0]}><Mat color={color} /></RoundedBox>
		<group position={[0, 0.95, 0.2]}><T3 text={top} size={0.34} color="#fff" depth={0.05} /></group>
		<group position={[0, -0.3, 0.17]}><T3 text={big} size={big.length > 1 ? 0.78 : 0.95} color={COL.ink} depth={0.12} emissive={0} /></group>
		{[-0.6, 0.6].map((x) => <mesh key={x} position={[x, 1.38, 0]}><cylinderGeometry args={[0.07, 0.07, 0.4, 12]} /><Mat color="#c9ced8" metal={0.9} /></mesh>)}
	</group>
);

export const Doc = ({title, color = COL.blue, sub}: {title: string; color?: string; sub?: string}) => (
	<group>
		<RoundedBox args={[2.6, 3.3, 0.08]} radius={0.05}><Mat color="#fbfaf5" rough={0.7} /></RoundedBox>
		<RoundedBox args={[2.6, 0.7, 0.1]} radius={0.05} position={[0, 1.3, 0.01]}><Mat color={color} /></RoundedBox>
		<group position={[0, 1.3, 0.08]}><T3 text={title} size={0.28} color="#fff" depth={0.03} /></group>
		{sub ? <group position={[0, 0.55, 0.06]}><T3 text={sub} size={0.2} color={COL.ink} depth={0.02} emissive={0} /></group> : null}
		{[0.1, -0.25, -0.6, -0.95, -1.3].map((y, i) => <mesh key={i} position={[i % 2 ? -0.15 : 0, y, 0.05]}><boxGeometry args={[i % 2 ? 1.7 : 2.0, 0.09, 0.01]} /><meshBasicMaterial color="#c9c6bb" /></mesh>)}
	</group>
);

export const Laptop = ({children}: {children?: React.ReactNode}) => (
	<group>
		<RoundedBox args={[3.4, 0.14, 2.2]} radius={0.05} position={[0, -1.1, 0.6]}><Mat color="#8a90a2" metal={0.7} rough={0.3} /></RoundedBox>
		<group position={[0, -1.05, -0.45]} rotation={[-0.2, 0, 0]}>
			<RoundedBox args={[3.4, 2.2, 0.1]} radius={0.05} position={[0, 1.1, 0]}><Mat color="#8a90a2" metal={0.7} rough={0.3} /></RoundedBox>
			<mesh position={[0, 1.1, 0.055]}><planeGeometry args={[3.15, 1.95]} /><meshStandardMaterial color="#0d2b20" emissive="#0d2b20" emissiveIntensity={0.6} /></mesh>
			<group position={[0, 1.1, 0.08]}>{children}</group>
		</group>
	</group>
);

export const QR = ({size = 1.2, seed = 3}: {size?: number; seed?: number}) => {
	const cells = useMemo(() => {
		let s = seed; const out: number[][] = []; const n = 9;
		for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { s = (s * 16807) % 2147483647; const corner = (i < 3 && j < 3) || (i < 3 && j > 5) || (i > 5 && j < 3); if (corner ? (i % 2 === 0 || j % 2 === 0) : s % 2) out.push([i, j]); }
		return out;
	}, [seed]);
	const c = size / 9;
	return (
		<group>
			<mesh><planeGeometry args={[size * 1.15, size * 1.15]} /><meshBasicMaterial color="#fff" /></mesh>
			{cells.map(([i, j], k) => <mesh key={k} position={[-size / 2 + c * (j + 0.5), size / 2 - c * (i + 0.5), 0.01]}><planeGeometry args={[c * 0.95, c * 0.95]} /><meshBasicMaterial color="#111" /></mesh>)}
		</group>
	);
};

export const Clock = ({t = 0}: {t?: number}) => (
	<group>
		<mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[1.2, 1.2, 0.25, 48]} /><Mat color="#f5f5f0" rough={0.6} /></mesh>
		<mesh position={[0, 0, -0.01]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[1.2, 0.1, 12, 48]} /><Mat color={COL.red} /></mesh>
		{Array.from({length: 12}, (_, i) => <mesh key={i} position={[Math.sin(i * Math.PI / 6) * 0.98, Math.cos(i * Math.PI / 6) * 0.98, 0.14]}><boxGeometry args={[0.06, 0.16, 0.02]} /><meshBasicMaterial color={COL.ink} /></mesh>)}
		<group rotation={[0, 0, -t * Math.PI * 2]}><mesh position={[0, 0.38, 0.16]}><boxGeometry args={[0.07, 0.8, 0.03]} /><meshBasicMaterial color={COL.ink} /></mesh></group>
		<group rotation={[0, 0, -t * Math.PI * 2 / 12 - 1]}><mesh position={[0, 0.25, 0.18]}><boxGeometry args={[0.1, 0.55, 0.03]} /><meshBasicMaterial color={COL.red} /></mesh></group>
	</group>
);

const triShape = (() => { const s = new THREE.Shape(); s.moveTo(0, 1.1); s.lineTo(1.25, -1); s.lineTo(-1.25, -1); s.closePath(); return s; })();
export const Warn = ({color = COL.yel}: {color?: string}) => (
	<group>
		<mesh position={[0, 0, -0.15]}><extrudeGeometry args={[triShape, {depth: 0.3, bevelEnabled: true, bevelSize: 0.08, bevelThickness: 0.08, bevelSegments: 3}]} /><Mat color={color} /></mesh>
		<group position={[0, -0.25, 0.25]}><T3 text="!" size={1.0} color={COL.ink} depth={0.08} emissive={0} /></group>
	</group>
);

const shieldShape = (() => { const s = new THREE.Shape(); s.moveTo(0, 1.3); s.quadraticCurveTo(0.7, 1.05, 1.15, 1.1); s.quadraticCurveTo(1.2, -0.4, 0, -1.4); s.quadraticCurveTo(-1.2, -0.4, -1.15, 1.1); s.quadraticCurveTo(-0.7, 1.05, 0, 1.3); return s; })();
export const Shield = ({color = COL.green}: {color?: string}) => (
	<group>
		<mesh position={[0, 0, -0.15]}><extrudeGeometry args={[shieldShape, {depth: 0.3, bevelEnabled: true, bevelSize: 0.08, bevelThickness: 0.08, bevelSegments: 3}]} /><Mat color={color} metal={0.4} /></mesh>
		<group position={[0, 0, 0.26]}><Check color="#fff" s={0.8} /></group>
	</group>
);

export const Check = ({color = COL.green, s = 1}: {color?: string; s?: number}) => (
	<group scale={s}>
		<mesh position={[-0.35, -0.1, 0]} rotation={[0, 0, Math.PI / 4]}><boxGeometry args={[0.22, 0.7, 0.2]} /><Mat color={color} emissive={0.2} /></mesh>
		<mesh position={[0.2, 0.15, 0]} rotation={[0, 0, -Math.PI / 5]}><boxGeometry args={[0.22, 1.25, 0.2]} /><Mat color={color} emissive={0.2} /></mesh>
	</group>
);
export const Cross = ({color = COL.red, s = 1}: {color?: string; s?: number}) => (
	<group scale={s}>
		<mesh rotation={[0, 0, Math.PI / 4]}><boxGeometry args={[0.25, 1.4, 0.2]} /><Mat color={color} emissive={0.2} /></mesh>
		<mesh rotation={[0, 0, -Math.PI / 4]}><boxGeometry args={[0.25, 1.4, 0.2]} /><Mat color={color} emissive={0.2} /></mesh>
	</group>
);

export const Btn = ({label, color, w = 3.4, h = 1.1}: {label: string; color: string; w?: number; h?: number}) => (
	<group>
		<RoundedBox args={[w, h, 0.4]} radius={0.25} smoothness={4}><Mat color={color} emissive={0.15} /></RoundedBox>
		<group position={[0, 0, 0.24]}><T3 text={label} size={h * 0.36} color="#fff" depth={0.06} /></group>
	</group>
);

export const Tile = ({color, label}: {color: string; label: string}) => (
	<group>
		<RoundedBox args={[1.1, 1.1, 0.25]} radius={0.22} smoothness={4}><Mat color={color} emissive={0.12} /></RoundedBox>
		<group position={[0, 0, 0.16]}><T3 text={label} size={0.42} color="#fff" depth={0.05} /></group>
	</group>
);

export const Envelope = ({open = 0}: {open?: number}) => {
	const flap = useMemo(() => { const s = new THREE.Shape(); s.moveTo(-1.5, 0); s.lineTo(1.5, 0); s.lineTo(0, -1.0); s.closePath(); return s; }, []);
	return (
		<group>
			<RoundedBox args={[3, 2, 0.15]} radius={0.05}><Mat color="#f3ead7" rough={0.7} /></RoundedBox>
			<group position={[0, 1, 0.09]} rotation={[open * Math.PI * 0.85, 0, 0]}>
				<mesh><extrudeGeometry args={[flap, {depth: 0.03, bevelEnabled: false}]} /><Mat color="#e5d7b8" rough={0.7} /></mesh>
			</group>
			<mesh position={[0, 0.15, 0.1]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.22, 0.22, 0.05, 24]} /><Mat color={COL.red} /></mesh>
		</group>
	);
};

export const Bar = ({h, color, w = 1.1}: {h: number; color: string; w?: number}) => (
	<mesh position={[0, h / 2, 0]}><boxGeometry args={[w, Math.max(0.01, h), w * 0.7]} /><Mat color={color} emissive={0.15} /></mesh>
);

export const Arrow = ({len = 2, color = COL.yel}: {len?: number; color?: string}) => (
	<group rotation={[0, 0, -Math.PI / 2]}>
		<mesh position={[0, len / 2 - 0.2, 0]}><cylinderGeometry args={[0.09, 0.09, len - 0.4, 16]} /><Mat color={color} /></mesh>
		<mesh position={[0, len - 0.2, 0]}><coneGeometry args={[0.25, 0.45, 20]} /><Mat color={color} /></mesh>
	</group>
);

export const Person = ({color = COL.teal}: {color?: string}) => (
	<group>
		<mesh position={[0, 0.55, 0]}><sphereGeometry args={[0.32, 24, 24]} /><Mat color={color} /></mesh>
		<mesh position={[0, -0.25, 0]}><capsuleGeometry args={[0.38, 0.6, 8, 16]} /><Mat color={color} /></mesh>
	</group>
);

export const Plane = ({color = '#e8ebf2'}: {color?: string}) => (
	<group rotation={[0, 0, -0.3]}>
		<mesh rotation={[0, 0, Math.PI / 2]}><capsuleGeometry args={[0.22, 1.6, 8, 16]} /><Mat color={color} metal={0.5} /></mesh>
		<mesh position={[0.05, 0, 0]}><boxGeometry args={[0.5, 0.05, 2.2]} /><Mat color={color} metal={0.5} /></mesh>
		<mesh position={[-0.85, 0.3, 0]}><boxGeometry args={[0.3, 0.5, 0.05]} /><Mat color={COL.red} /></mesh>
	</group>
);

export const Chain = ({n = 5, gap = 0, color = '#c9ced8'}: {n?: number; gap?: number; color?: string}) => (
	<group>
		{Array.from({length: n}, (_, i) => {
			const mid = (n - 1) / 2; const off = i > mid ? gap : i < mid ? -gap : 0;
			return <mesh key={i} position={[(i - mid) * 0.55 + off, 0, 0]} rotation={[i % 2 ? Math.PI / 2 : 0, 0, Math.PI / 2]}><torusGeometry args={[0.3, 0.08, 12, 28]} /><Mat color={color} metal={0.9} rough={0.2} /></mesh>;
		})}
	</group>
);
