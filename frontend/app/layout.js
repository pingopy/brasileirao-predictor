export const metadata = { title: 'Brasileirao Predictor' };
export default function Layout({ children }) {
  return <html lang="pt-BR"><body style={{margin:0,background:'#101725',color:'#edf2fb',fontFamily:'Arial,sans-serif'}}>
    <nav aria-label="Navegacao principal" style={{padding:16,display:'flex',gap:24}}><a href="/" style={{color:'inherit'}}>Painel</a><a href="/placares" style={{color:'inherit'}}>Previsao de placares</a></nav>
    {children}</body></html>;
}
