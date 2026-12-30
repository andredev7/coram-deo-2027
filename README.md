# Coram Deo · Plano Bíblico 2027

Aplicativo instalável (PWA) da Coram Deo Church para o plano anual de leitura bíblica.

- Front-end estático publicado no GitHub Pages.
- Autenticação, perfis, leituras e medalhas no Supabase.
- As tabelas usam Row Level Security (RLS).
- O deploy é automatizado pelo GitHub Actions em `.github/workflows/pages.yml`.

A chave publishable do Supabase no front-end é pública por projeto; a segurança dos dados depende das políticas RLS no banco. Nunca publique a chave `service_role`.

Após publicar, configure em Supabase > Authentication > URL Configuration:
- Site URL: URL do GitHub Pages.
- Redirect URLs: mesma URL, incluindo a barra final.

O PWA é distribuído pelo link e pode ser adicionado à tela inicial no Android e iPhone. Não é um app listado nas lojas.
