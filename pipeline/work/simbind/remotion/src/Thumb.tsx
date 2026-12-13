import React from 'react';
import {AbsoluteFill, staticFile, Img} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {COL, Lights, Phone, Calendar, Cross, Sim, T3} from './lib3d';
const css = `@font-face { font-family: 'Baloo'; src: url('${staticFile('Baloo2-ExtraBold.ttf')}'); }`;
export const Thumb = () => (
	<AbsoluteFill style={{background: 'radial-gradient(ellipse at 70% 45%, #2b3352 0%, #181b26 60%, #101219 100%)'}}>
		<style>{css}</style>
		<ThreeCanvas width={1280} height={720} camera={{fov: 40, position: [0, 0.3, 8.5]}}>
			<Lights />
			<group position={[2.4, -0.2, 0]} rotation={[0, -0.35, 0.05]}>
				<Phone simOut={0.45} screen="#3a0f14"><group position={[0, -0.1, 0.1]}><Cross s={1.1} /></group></Phone>
			</group>
			<group position={[4.4, 1.95, -0.5]} rotation={[0, -0.4, 0.1]} scale={0.5}><Calendar top="JAN" big="1" /></group>
		</ThreeCanvas>
		<div style={{position: 'absolute', left: 50, top: 70, fontFamily: 'Baloo', lineHeight: 0.95}}>
			<div style={{fontSize: 150, color: COL.yel, textShadow: '0 10px 0 rgba(0,0,0,0.5)'}}>WHATSAPP</div>
			<div style={{fontSize: 150, color: '#fff', textShadow: '0 10px 0 rgba(0,0,0,0.5)'}}>BAND?</div>
			<div style={{display: 'inline-block', marginTop: 30, background: COL.red, color: '#fff', fontSize: 62, padding: '12px 30px 2px', borderRadius: 16, transform: 'rotate(-2deg)'}}>SARKAR NE RULE BADLA</div>
		</div>
		<div style={{position: 'absolute', left: 50, bottom: 40, display: 'flex', alignItems: 'center', gap: 14}}>
			<Img src={staticFile('logo.png')} style={{width: 64, height: 64, borderRadius: 32}} />
			<span style={{fontFamily: 'Baloo', fontSize: 38, color: '#fff', paddingTop: 6}}>KHABAR KA HISAB</span>
		</div>
	</AbsoluteFill>
);
