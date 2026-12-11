// Draw a tile at device resolution, retaining the object across different viewport shapes.
function createStudioFrameRenderer(canvas, sourceWidth, sourceHeight, matte) {
  const context = canvas.getContext('2d');
  if (!context) return null;
  return (image, column, row) => {
    const sx = column * sourceWidth;
    const sy = row * sourceHeight;
    const displayWidth = Math.max(1, canvas.clientWidth);
    const displayHeight = Math.max(1, canvas.clientHeight);
    const pixelRatio = Math.min(devicePixelRatio || 1, 2, 1920 / Math.max(displayWidth, displayHeight));
    const width = Math.max(1, Math.round(displayWidth * pixelRatio));
    const height = Math.max(1, Math.round(displayHeight * pixelRatio));
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
    }
    const scale = Math.min(width / sourceWidth, height / sourceHeight) * 1.10;
    const dw = Math.round(sourceWidth * scale);
    const dh = Math.round(sourceHeight * scale);
    const x = Math.round((width - dw) / 2);
    const y = Math.round((height - dh) / 2);
    if (x > 0 || y > 0) {
      context.fillStyle = matte;
      context.fillRect(0, 0, width, height);
    }
    context.drawImage(image, sx, sy, sourceWidth, sourceHeight, x, y, dw, dh);
  };
}
