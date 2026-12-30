# Plano Bíblico Coram Deo 2027

Aplicativo instalável (PWA) da Coram Deo Church para o plano anual de leitura bíblica.

- A entrada dos membros pede apenas o nome.
- Por trás da interface, o Supabase cria uma sessão anônima segura para associar perfil, progresso e medalhas.
- A comunidade lê perfis reais cadastrados no banco, sem e-mail público.
- O progresso fica associado à sessão anônima do navegador.

## Importante sobre a entrada pelo nome

Ative **Authentication → Sign In / Providers → Anonymous Sign-Ins** no painel Supabase. Sem isso, o Supabase bloqueia a criação de novos perfis.

Perfis anônimos não podem ser recuperados depois de sair, limpar os dados do navegador ou trocar de aparelho. Para manter o mesmo progresso, a pessoa deve usar o mesmo aparelho e navegador.

A chave publishable pode estar no front-end. Nunca coloque uma chave secreta ou service_role no site. O banco continua protegido por Row Level Security.

O site é publicado automaticamente no GitHub Pages pelo workflow em `.github/workflows/pages.yml`.
