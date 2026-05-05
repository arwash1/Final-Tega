import { useMemo } from 'react';

const STAR_COUNT = 120;

function seededRandom(seed: number) {
  const x = Math.sin(seed * 9999) * 10000;
  return x - Math.floor(x);
}

export function Starfield() {
  const stars = useMemo(() => {
    return Array.from({ length: STAR_COUNT }, (_, i) => {
      const r = seededRandom(i);
      const r2 = seededRandom(i + 1000);
      const r3 = seededRandom(i + 2000);
      const r4 = seededRandom(i + 3000);
      const r5 = seededRandom(i + 4000);
      return {
        left: `${r * 100}%`,
        top: `${r2 * 100}%`,
        size: r3 < 0.2 ? 1 : r3 < 0.4 ? 1.5 : r3 < 0.6 ? 2 : r3 < 0.8 ? 2.5 : r3 < 0.95 ? 3 : 3.5,
        opacity: 0.35 + r * 0.55,
        duration: 6 + r4 * 5,
        delay: r5 * 3,
      };
    });
  }, []);

  return (
    <div
      className="fixed inset-0 z-0 pointer-events-none overflow-hidden"
      aria-hidden
    >
      {stars.map((star, i) => (
        <div
          key={i}
          className="absolute rounded-full bg-white"
          style={{
            left: star.left,
            top: star.top,
            width: star.size,
            height: star.size,
            opacity: star.opacity,
            animation: `starFloat ${star.duration}s ease-in-out ${star.delay}s infinite`,
          }}
        />
      ))}
    </div>
  );
}
