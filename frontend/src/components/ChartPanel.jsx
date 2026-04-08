import { useEffect, useRef } from 'react';
import Chart from 'chart.js/auto';

export default function ChartPanel({ title, type, data, options }) {
  const canvasRef = useRef(null);
  const chartRef = useRef(null);

  useEffect(() => {
    if (!canvasRef.current) {
      return undefined;
    }

    // Chart.js owns the canvas instance, so destroy before repainting.
    chartRef.current?.destroy();
    chartRef.current = new Chart(canvasRef.current, {
      type,
      data,
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'bottom',
          },
        },
        ...options,
      },
    });

    return () => chartRef.current?.destroy();
  }, [data, options, type]);

  return (
    <section className="panel chart-panel">
      <div className="panel-heading">
        <h2>{title}</h2>
      </div>
      <div className="chart-canvas">
        <canvas ref={canvasRef} aria-label={title} />
      </div>
    </section>
  );
}
