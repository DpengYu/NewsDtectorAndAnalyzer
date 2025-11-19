/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  images: {
    domains: [
      'localhost',
      'img.youtube.com',
      'wx1.sinaimg.cn',
      'p3-pc.douyinpic.com',
      'mmbiz.qpic.cn',
      'www.reddit.com',
      'www.googleapis.com',
      'cdn.bigmodel.cn'
    ],
  },
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
}

module.exports = nextConfig