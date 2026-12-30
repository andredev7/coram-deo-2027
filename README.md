# Plano Bíblico Coram Deo 2027

## Endereço do aplicativo

https://coramdeochurch.github.io/plano-biblico/


Aplicativo instalável (PWA) da Coram Deo Church para o plano anual de leitura bíblica.

- A entrada dos membros pede apenas o nome.
- Por trás da interface, o Supabase cria uma sessão anônima segura para associar perfil, progresso e medalhas.
- A comunidade lê perfis reais cadastrados no banco, sem e-mail público.
- O progresso fica associado à sessão anônima do navegador.

## Recuperação de conta dos participantes

O primeiro acesso continua sendo feito somente com o nome. Para proteger o progresso, o participante pode abrir **Meu perfil → Vincular e-mail para recuperar meu progresso**.

1. Informe um e-mail que ainda não esteja vinculado a outra conta.
2. Abra a mensagem de confirmação no mesmo navegador em que iniciou a vinculação.
3. Volte ao aplicativo e crie uma senha.
4. Em outro aparelho, use **Já tenho uma conta? Entrar com e-mail** para recuperar o mesmo perfil, leituras e medalhas.

A vinculação atualiza a conta anônima existente com `updateUser()`; não cria um segundo usuário, portanto mantém o mesmo ID associado às leituras. O app não mescla automaticamente dados de contas diferentes quando o e-mail já está em uso.

Membros que ainda não vincularam um e-mail continuam dependentes do mesmo navegador/aparelho. A vinculação precisa ser feita enquanto ainda estão conectados ao perfil original.

Mantenha a confirmação de e-mail ativada em **Supabase → Authentication → Providers → Email**. Ela é necessária para validar que o endereço realmente pertence ao participante.

A chave publishable pode estar no front-end. Nunca coloque uma chave secreta ou service_role no site. O banco continua protegido por Row Level Security.

O site é publicado automaticamente no GitHub Pages pelo workflow em `.github/workflows/pages.yml`.
