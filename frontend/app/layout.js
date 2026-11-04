import './globals.css';
import Navigation from './navigation';
export const metadata={title:'Brasileirão Predictor',description:'Previsões experimentais e simulações de placares do Brasileirão.'};
export default function Layout({children}){return <html lang="pt-BR"><body><a className="skip-link" href="#main-content">Pular para o conteúdo</a><Navigation/>{children}</body></html>;}
