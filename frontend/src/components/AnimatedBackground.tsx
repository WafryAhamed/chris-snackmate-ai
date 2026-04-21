import React from 'react';
import { motion } from 'framer-motion';
interface Triangle {
  top: string;
  left: string;
  size: number;
  rotate: number;
  duration: number;
  delay: number;
  opacity: number;
}
const TRIANGLES: Triangle[] = [
{
  top: '8%',
  left: '6%',
  size: 220,
  rotate: 15,
  duration: 42,
  delay: 0,
  opacity: 0.28
},
{
  top: '60%',
  left: '78%',
  size: 300,
  rotate: -20,
  duration: 55,
  delay: 2,
  opacity: 0.22
},
{
  top: '72%',
  left: '10%',
  size: 160,
  rotate: 45,
  duration: 38,
  delay: 1,
  opacity: 0.25
},
{
  top: '18%',
  left: '70%',
  size: 180,
  rotate: -10,
  duration: 46,
  delay: 3,
  opacity: 0.2
},
{
  top: '40%',
  left: '45%',
  size: 120,
  rotate: 30,
  duration: 35,
  delay: 0.5,
  opacity: 0.15
}];

const PARTICLES = Array.from({
  length: 28
}).map((_, i) => ({
  id: i,
  top: Math.random() * 100,
  left: Math.random() * 100,
  size: Math.random() * 2 + 1,
  duration: Math.random() * 8 + 6,
  delay: Math.random() * 5
}));
export function AnimatedBackground() {
  return (
    <div className="pointer-events-none fixed inset-0 overflow-hidden z-0">
      {TRIANGLES.map((t, i) =>
      <motion.div
        key={i}
        className="absolute"
        style={{
          top: t.top,
          left: t.left,
          width: t.size,
          height: t.size,
          opacity: t.opacity,
          filter: 'blur(6px)'
        }}
        animate={{
          rotate: [t.rotate, t.rotate + 360],
          y: [0, -20, 0],
          x: [0, 15, 0]
        }}
        transition={{
          rotate: {
            duration: t.duration,
            repeat: Infinity,
            ease: 'linear',
            delay: t.delay
          },
          y: {
            duration: t.duration / 2,
            repeat: Infinity,
            ease: 'easeInOut'
          },
          x: {
            duration: t.duration / 2,
            repeat: Infinity,
            ease: 'easeInOut'
          }
        }}>
        
          <svg viewBox="0 0 100 100" className="w-full h-full">
            <defs>
              <linearGradient
              id={`tri-${i}`}
              x1="0%"
              y1="0%"
              x2="100%"
              y2="100%">
              
                <stop offset="0%" stopColor="#FF3B3B" />
                <stop offset="55%" stopColor="#FF6A00" />
                <stop offset="100%" stopColor="#C70039" />
              </linearGradient>
            </defs>
            <polygon points="50,5 95,90 5,90" fill={`url(#tri-${i})`} />
          </svg>
        </motion.div>
      )}

      {PARTICLES.map((p) =>
      <motion.span
        key={p.id}
        className="absolute rounded-full bg-red-400"
        style={{
          top: `${p.top}%`,
          left: `${p.left}%`,
          width: p.size,
          height: p.size,
          boxShadow: '0 0 6px rgba(255,59,59,0.6)'
        }}
        animate={{
          opacity: [0.1, 0.7, 0.1],
          y: [0, -40, 0]
        }}
        transition={{
          duration: p.duration,
          delay: p.delay,
          repeat: Infinity,
          ease: 'easeInOut'
        }} />

      )}

      <div className="absolute inset-0 bg-gradient-to-b from-transparent via-transparent to-black/60" />
    </div>);

}