import React from 'react';
import {AbsoluteFill, staticFile, Img} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {COL, Lights, T3, Mat} from './lib3d';
const css = `@font-face { font-family: 'Baloo'; src: url('${staticFile('Baloo2-ExtraBold.ttf')}'); }`;
const GOLD = '#F5C542';
const Coin = ({p, r}: {p: [number, number, number]; r: number}) => (
	<group position={p} rotation={[Math.PI / 2 - 0.5, r, 0.3]}>
		<mesh><cylinderGeometry args={[0.55, 0.55, 0.12, 40]} /><Mat color={GOLD} metal={0.85} rough={0.25} /></mesh>
	</group>
);
export const KThumb = () => (
	<AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #2b3352 0%, #181b26 55%, #0f1118 100%)'}}>
		<style>{css}</style>
		<div style={{position: 'absolute', top: 90, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
			<div style={{background: COL.red, color: '#fff', fontFamily: 'Baloo', fontSize: 64, padding: '14px 36px 4px', borderRadius: 18, transform: 'rotate(-2deg)', boxShadow: '0 12px 0 rgba(0,0,0,0.4)'}}>CM KAMAL YOJANA</div>
		</div>
		<div style={{position: 'absolute', top: 230, left: 0, right: 0, textAlign: 'center', fontFamily: 'Baloo', lineHeight: 0.95, textShadow: '0 10px 0 rgba(0,0,0,0.55)'}}>
			<div style={{fontSize: 92, color: '#fff'}}>UP KI MAHILAON KO</div>
		</div>
		<div style={{position: 'absolute', top: 330, left: 0, right: 0, height: 360}}>
			<ThreeCanvas width={1080} height={360} camera={{fov: 30, position: [0, 0, 9]}}>
				<Lights />
				<group rotation={[0.08, -0.12, 0]}><T3 text="Rs 20,000" size={1.32} color={GOLD} depth={0.4} emissive={0.35} /></group>
				
			</ThreeCanvas>
		</div>
		<div style={{position: 'absolute', top: 700, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
			<div style={{background: COL.yel, color: COL.ink, fontFamily: 'Baloo', fontSize: 66, padding: '14px 34px 4px', borderRadius: 18, transform: 'rotate(1.5deg)', boxShadow: '0 12px 0 rgba(0,0,0,0.4)', textAlign: 'center', lineHeight: 1.05}}>+ ₹10 LAKH BINA BYAAJ LOAN</div>
		</div>
		<div style={{position: 'absolute', left: 90, top: 860, width: 900, height: 900, borderRadius: '50%', background: 'radial-gradient(circle, rgba(0,191,165,0.32) 0%, rgba(0,0,0,0) 65%)'}} />
		<Img src={staticFile('mouth/s_mid.png')} style={{position: 'absolute', left: 90, top: 900, width: 900}} />
		<div style={{position: 'absolute', left: 0, right: 0, top: 1660, display: 'flex', justifyContent: 'center'}}>
			<div style={{background: '#fff', color: COL.ink, fontFamily: 'Baloo', fontSize: 58, padding: '12px 30px 2px', borderRadius: 16, boxShadow: '0 10px 0 rgba(0,0,0,0.4)', display: 'flex', alignItems: 'center', gap: 16}}>
				<span style={{background: COL.green, color: '#fff', padding: '2px 18px 0', borderRadius: 10}}>KAISE MILEGA?</span> POORI JAANKARI
			</div>
		</div>
	</AbsoluteFill>
);
