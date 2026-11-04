'use client';
import Link from 'next/link';
import {usePathname} from 'next/navigation';
export default function Navigation(){
  const path=usePathname();
  return <header className="topbar"><div className="nav-shell"><Link className="brand" href="/"><span className="brand-mark" aria-hidden="true">BP</span><span>Brasileirão Predictor</span></Link><nav className="nav-links" aria-label="Navegação principal">{[['/','Visão geral'],['/placares','Placares e simulações']].map(([href,label])=><Link key={href} href={href} className={path===href?'active':''} aria-current={path===href?'page':undefined}>{label}</Link>)}</nav></div></header>;
}
