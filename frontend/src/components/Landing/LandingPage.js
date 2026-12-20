import React from 'react';
import { Link } from 'react-router-dom';
import heroGlobeImg from '../../assets/hero-globe.jpg';
import {
  IconSatellite,
  IconLayers,
  IconSearch,
  IconFileText,
  IconArrowRight,
} from '../Common/Icons';

const SATELLITE_TILE_URL =
  'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/16/24642/19303';

const LandingPage = () => {

  return (
    <div style={{
      background: 'linear-gradient(135deg, #060D1A 0%, #0B172A 55%, #0F2038 100%)',
      color: '#F8FAFC',
      minHeight: '100vh',
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'space-between',
    }}>
      {/* Top Navigation Bar */}
      <header style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.08)' }}>
        <div className="container" style={{ height: '72px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '16px' }}>
          <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: '10px', textDecoration: 'none', color: '#FFFFFF', fontWeight: 800, fontSize: '18px', letterSpacing: '0.04em' }}>
            <span style={{ width: '34px', height: '34px', borderRadius: '8px', background: '#1D4ED8', color: '#FFFFFF', display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }}>
              <IconSatellite size={18} />
            </span>
            <span>CONSTRUPEX</span>
          </Link>

          <nav className="nav-desktop" style={{ display: 'flex', alignItems: 'center', gap: '32px' }}>
            <a href="#platform" style={{ textDecoration: 'none', color: '#CBD5E1', fontSize: '14px', fontWeight: 500 }}>Platform</a>
            <a href="#capabilities" style={{ textDecoration: 'none', color: '#CBD5E1', fontSize: '14px', fontWeight: 500 }}>Capabilities</a>
            <a href="#use-cases" style={{ textDecoration: 'none', color: '#CBD5E1', fontSize: '14px', fontWeight: 500 }}>Use Cases</a>
            <a href="#about" style={{ textDecoration: 'none', color: '#CBD5E1', fontSize: '14px', fontWeight: 500 }}>About</a>
          </nav>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Link to="/login" className="btn btn-sm" style={{ background: 'rgba(255,255,255,0.06)', color: '#FFFFFF', border: '1px solid rgba(255,255,255,0.18)' }}>
              Login
            </Link>
            <Link to="/register" className="btn btn-primary btn-sm">
              Sign Up
            </Link>
          </div>
        </div>
      </header>

      {/* Main Hero */}
      <main id="platform" className="container" style={{ paddingTop: '36px', paddingBottom: '36px', flex: 1, display: 'flex', alignItems: 'center' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1.15fr 1fr', gap: '32px', alignItems: 'center', width: '100%' }}>
          <div>
            <div style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '8px',
              padding: '6px 14px',
              borderRadius: '9999px',
              background: 'rgba(14, 165, 233, 0.14)',
              border: '1px solid rgba(56, 189, 248, 0.3)',
              color: '#38BDF8',
              fontSize: '13px',
              fontWeight: 600,
              marginBottom: '20px',
            }}>
              <IconSatellite size={14} />
              Geospatial Intelligence Platform
            </div>

            <h1 style={{ fontSize: 'clamp(32px, 3.8vw, 46px)', fontWeight: 800, letterSpacing: '-0.03em', lineHeight: 1.12, color: '#FFFFFF', marginBottom: '18px' }}>
              Detect. Analyze. Monitor<br />Construction Activity.
            </h1>

            <p style={{ fontSize: '16px', color: '#94A3B8', marginBottom: '28px', maxWidth: '500px', lineHeight: 1.6 }}>
              AI-powered analysis of satellite imagery to identify, monitor, and report construction changes with high accuracy.
            </p>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '14px' }}>
              <Link to="/register" className="btn btn-primary btn-lg">
                Get Started
                <IconArrowRight size={16} />
              </Link>
            </div>
          </div>

          <div style={{ position: 'relative', minHeight: '400px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <img
              src={heroGlobeImg}
              alt="Orbital Earth view with urban construction site and satellite"
              style={{
                width: '100%',
                height: '400px',
                objectFit: 'cover',
                display: 'block',
                WebkitMaskImage: 'radial-gradient(ellipse at 55% 50%, black 48%, transparent 82%)',
                maskImage: 'radial-gradient(ellipse at 55% 50%, black 48%, transparent 82%)',
              }}
            />

            <div style={{
              position: 'absolute',
              top: '20px',
              right: '20px',
              background: 'rgba(255, 255, 255, 0.96)',
              color: '#0F172A',
              borderRadius: '12px',
              padding: '10px 14px',
              boxShadow: '0 10px 25px rgba(0, 0, 0, 0.3)',
              display: 'flex',
              alignItems: 'center',
              gap: '10px',
            }}>
              <span style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#EF4444' }} />
              <div>
                <div style={{ fontSize: '12px', fontWeight: 700 }}>Construction Detected</div>
                <div style={{ fontSize: '11px', fontWeight: 600, color: '#059669' }}>Active Site Overlay</div>
              </div>
            </div>

            <div style={{ position: 'absolute', bottom: '16px', right: '16px', display: 'flex', gap: '10px' }}>
              <div style={{ width: '116px', background: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(255,255,255,0.2)', borderRadius: '10px', padding: '8px' }}>
                <img src={SATELLITE_TILE_URL} alt="Before" style={{ width: '100%', height: '48px', objectFit: 'cover', borderRadius: '6px', marginBottom: '4px' }} />
                <div style={{ fontSize: '11px', fontWeight: 600, color: '#E2E8F0' }}>Before</div>
              </div>
              <div style={{ width: '116px', background: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(249, 115, 22, 0.55)', borderRadius: '10px', padding: '8px' }}>
                <img src={SATELLITE_TILE_URL} alt="After" style={{ width: '100%', height: '48px', objectFit: 'cover', borderRadius: '6px', marginBottom: '4px', filter: 'saturate(1.3)' }} />
                <div style={{ fontSize: '11px', fontWeight: 600, color: '#FDBA74' }}>After</div>
              </div>
            </div>
          </div>
        </div>
      </main>

      {/* Bottom 4-Column Capability Strip */}
      <section id="capabilities" style={{ borderTop: '1px solid rgba(255, 255, 255, 0.08)', background: 'rgba(7, 14, 26, 0.65)' }}>
        <div className="container" style={{ padding: '18px 24px', display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)' }}>
          {[
            { icon: <IconSatellite size={20} />, title: 'Satellite Analysis' },
            { icon: <IconLayers size={20} />, title: 'AI Detection' },
            { icon: <IconSearch size={20} />, title: 'Change Monitoring' },
            { icon: <IconFileText size={20} />, title: 'PDF Reports' },
          ].map((item, idx) => (
            <div key={idx} style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '8px',
              color: '#E2E8F0',
              fontSize: '14px',
              fontWeight: 600,
              borderRight: idx < 3 ? '1px solid rgba(255, 255, 255, 0.1)' : 'none',
              padding: '4px 12px',
            }}>
              <span style={{ color: '#38BDF8' }}>{item.icon}</span>
              <span>{item.title}</span>
            </div>
          ))}
        </div>
      </section>

      {/* Project & Platform Details */}
      <section id="use-cases" style={{ padding: '64px 0', background: '#0B172A', borderTop: '1px solid rgba(255, 255, 255, 0.08)' }}>
        <div className="container">
          <div style={{ maxWidth: '640px', marginBottom: '36px' }}>
            <div style={{ fontSize: '12px', fontWeight: 700, color: '#38BDF8', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '8px' }}>
              Platform Details
            </div>
            <h2 style={{ fontSize: '28px', fontWeight: 800, color: '#FFFFFF', marginBottom: '10px' }}>
              End-to-end geospatial construction monitoring
            </h2>
            <p style={{ fontSize: '15px', color: '#94A3B8', lineHeight: 1.6 }}>
              Construpex helps urban planners, civil engineers, and compliance teams track site progress, overlay KML boundaries, and generate PDF reports.
            </p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '20px' }}>
            {[
              { step: '01', title: 'Create Site Project', desc: 'Pin exact site coordinates on OpenStreetMap and define project metadata.' },
              { step: '02', title: 'Upload Imagery & KML', desc: 'Add satellite imagery and KML boundary files to your project workspace.' },
              { step: '03', title: 'Run AI & Change Detection', desc: 'Execute segmentation and before/after comparisons on site captures.' },
              { step: '04', title: 'Export Reports', desc: 'Generate downloadable PDF compliance reports and ZIP project archives.' },
            ].map((item) => (
              <div key={item.step} style={{ padding: '22px', borderRadius: '12px', background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)' }}>
                <div style={{ fontSize: '12px', fontWeight: 700, color: '#38BDF8', marginBottom: '6px' }}>STEP {item.step}</div>
                <h3 style={{ fontSize: '16px', fontWeight: 700, color: '#FFFFFF', marginBottom: '6px' }}>{item.title}</h3>
                <p style={{ fontSize: '13px', color: '#94A3B8', lineHeight: 1.55 }}>{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <footer id="about" style={{ padding: '24px 0', background: '#060D1A', borderTop: '1px solid rgba(255,255,255,0.08)' }}>
        <div className="container" style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '16px', fontSize: '13px', color: '#94A3B8' }}>
          <span style={{ fontWeight: 700, color: '#FFFFFF' }}>CONSTRUPEX</span>
          <div style={{ display: 'flex', gap: '20px' }}>
            <Link to="/login" style={{ color: '#CBD5E1', textDecoration: 'none' }}>Login</Link>
            <Link to="/register" style={{ color: '#CBD5E1', textDecoration: 'none' }}>Sign Up</Link>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;
