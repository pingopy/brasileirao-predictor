export default {
  async rewrites() {
    return [
      { source: '/api/sync', destination: `${process.env.COLLECTOR_INTERNAL_URL || 'http://collector:8001'}/status` },
      { source: '/api/:path*', destination: `${process.env.API_INTERNAL_URL || 'http://localhost:8000'}/:path*` }
    ];
  }
};
