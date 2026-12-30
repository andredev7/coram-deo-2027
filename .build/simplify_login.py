from pathlib import Path
import sys
import re

p = Path(sys.argv[1])
h = p.read_text(encoding="utf-8")

# Replace the whole access dialog using stable boundary markers.
start_marker = '<div class="auth-gate" id="authGate"'
end_marker = '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>'
start = h.find(start_marker)
end = h.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit("Não encontrei o bloco de acesso do app.")

auth_dialog = """<div class="auth-gate" id="authGate" role="dialog" aria-modal="true" aria-labelledby="authTitle">
  <div class="auth-panel">
    <div class="auth-brand"><img src="assets/coram-deo-logo.webp" alt=""><span>CORAM DEO CHURCH<br>PLANO DE LEITURA · 2027</span></div>
    <h2 id="authTitle">Vamos caminhar juntos?</h2>
    <p id="authSubtitle">Digite seu nome para entrar no plano bíblico e aparecer na comunidade.</p>
    <form id="authForm">
      <label for="authName">Seu nome</label>
      <input id="authName" type="text" autocomplete="name" maxlength="70" required placeholder="Como podemos chamar você?">
      <button class="auth-action" id="authSubmit" type="submit">Entrar</button>
    </form>
    <div class="auth-message" id="authMessage" role="status"></div>
    <div class="install-note">Seu perfil e seu progresso ficam salvos neste navegador. Para continuar com o mesmo perfil, use sempre este aparelho e navegador.</div>
  </div>
</div>

"""
h = h[:start] + auth_dialog + h[end:]

# Use the bundled logo's actual format.
h = h.replace("assets/coram-deo-logo.png", "assets/coram-deo-logo.webp")

# Load the Supabase SDK from a primary CDN, with an official fallback.
sdk_tags = end_marker + '\\n<script src="supabase-config.js"></script>\\n<script>'
sdk_loader = """<script src="supabase-config.js"></script>
<script>
window.CORAM_SUPABASE_SDK_READY = new Promise((resolve, reject) => {
  const sources = [
    "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2",
    "https://unpkg.com/@supabase/supabase-js@2"
  ];
  let index = 0;
  const loadNext = () => {
    if (window.supabase && typeof window.supabase.createClient === "function") {
      resolve(); return;
    }
    if (index >= sources.length) {
      reject(new Error("As duas fontes da biblioteca falharam ao carregar."));
      return;
    }
    const script = document.createElement("script");
    script.src = sources[index++];
    script.async = true;
    let finished = false;
    const timer = setTimeout(() => {
      if (finished) return;
      finished = true;
      loadNext();
    }, 8000);
    script.onload = () => {
      if (finished) return;
      finished = true;
      clearTimeout(timer);
      if (window.supabase && typeof window.supabase.createClient === "function") resolve();
      else loadNext();
    };
    script.onerror = () => {
      if (finished) return;
      finished = true;
      clearTimeout(timer);
      loadNext();
    };
    document.head.appendChild(script);
  };
  loadNext();
});
</script>
<script>"""
if sdk_tags not in h:
    raise SystemExit("Não encontrei a sequência original de scripts do Supabase.")
h = h.replace(sdk_tags, sdk_loader, 1)

# Rename app metadata shown by browsers and the installed PWA.
h = h.replace('<meta name="apple-mobile-web-app-title" content="Coram Deo 2027">',
              '<meta name="apple-mobile-web-app-title" content="Plano Bíblico 2027">')
h = h.replace('<title>Coram Deo • Plano Bíblico 2027</title>',
              '<title>Plano Bíblico Coram Deo 2027</title>')
h = h.replace('Plano de leitura bíblica 2027 da Coram Deo Church.',
              'Plano Bíblico Coram Deo 2027 — leitura diária da Palavra.')

# Remove account/email language from the profile area and clarify anonymous-profile persistence.
h = h.replace('<button id="logoutBtn" type="button">Sair da minha conta</button>', '')
h = h.replace('Seu progresso fica salvo na sua conta e sincronizado entre os aparelhos em que você entrar.',
              'Seu progresso fica salvo neste aparelho. Se limpar os dados do navegador ou trocar de aparelho, será necessário criar um novo perfil.')
h = h.replace('placeholder="Seu nome (opcional)"', 'placeholder="Seu nome"')
h = h.replace('Como podemos chamar você?</label><input id="name"', 'Seu nome no app</label><input id="name"')

# Simplify auth mode; name is always the only field.
h = re.sub(
    r"function setAuthMode\(mode\)\s*\{.*?\}\s*\nfunction showAuthGate",
    "function setAuthMode(){hideAuthMessage();$('authTitle').textContent='Vamos caminhar juntos?';$('authSubtitle').textContent='Digite seu nome para entrar no plano bíblico e aparecer na comunidade.';$('authSubmit').textContent='Entrar';}\nfunction showAuthGate",
    h,
    count=1,
    flags=re.S
)
if "function setAuthMode(mode)" in h:
    raise SystemExit("Não consegui substituir a função de modo de acesso.")

# Name-only access uses a Supabase anonymous user behind the scenes.
# The visible interface has no cadastro, email, or password fields.
new_submit = """async function authSubmit(e){
 e.preventDefault();if(busy)return;
 if(!supabase){showAuthMessage('O serviço de acesso ainda está carregando. Aguarde alguns segundos e tente novamente.','error');return;}
 const full_name=$('authName').value.trim();
 if(full_name.length<2){showAuthMessage('Digite seu nome (pelo menos 2 caracteres).','error');return;}
 busy=true;$('authSubmit').disabled=true;$('authSubmit').textContent='Entrando…';hideAuthMessage();
 try{
  const {data,error}=await supabase.auth.signInAnonymously({options:{data:{full_name}}});
  if(error)throw error;
  if(data.user)await loadAccount(data.user);
 }catch(err){
  const message=(err?.message||'Não foi possível entrar. Tente novamente.');
  if(/anonymous|disabled|not enabled/i.test(message)){
   showAuthMessage('O acesso pelo nome precisa ser ativado no Supabase: Authentication → Sign In / Providers → Anonymous Sign-Ins. Ative essa opção e tente novamente.','error');
  }else showAuthMessage(message,'error');
 }finally{$('authSubmit').disabled=false;$('authSubmit').textContent='Entrar';busy=false;}
}
"""
h, n = re.subn(r"async function authSubmit\(e\)\s*\{.*?\n\}\s*\nasync function startApp\(\)",
               new_submit + "\nasync function startApp()",
               h, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Não consegui substituir a função de entrada.")

h = h.replace(" $('authSwitch').onclick=()=>setAuthMode(authMode==='login'?'signup':'login');$('authForm').addEventListener('submit',authSubmit);",
              " $('authForm').addEventListener('submit',authSubmit);")
h = h.replace(" $('logoutBtn').onclick=async()=>{const {error}=await supabase.auth.signOut();if(error)alert('Não foi possível sair. Tente novamente.');};", "")
h = h.replace("showAuthGate();setAuthMode('login');", "showAuthGate();setAuthMode();")
h = h.replace("setAuthMode('login');showAuthGate();", "setAuthMode();showAuthGate();")
h = h.replace("(user.user_metadata?.full_name||user.email?.split('@')[0]||'Membro')",
              "(user.user_metadata?.full_name||'Membro da comunidade')")

# Update copy that referred to email-based login.
h = h.replace("Conta conectada:", "Perfil conectado:")
h = h.replace("Seu e-mail não aparece para os outros membros.", "Seu nome aparece na comunidade da igreja.")

# Guardrails: fail the deployment if any old credential UI remains.
for stale in ['id="authEmail"', 'id="authPassword"', 'id="authSwitch"', 'signInWithPassword', 'auth.signUp']:
    if stale in h:
        raise SystemExit("O HTML ainda contém um elemento antigo: " + stale)
if 'signInAnonymously' not in h or 'id="authName"' not in h:
    raise SystemExit("A entrada simples por nome não foi aplicada.")
if 'CORAM_SUPABASE_SDK_READY' not in h or 'unpkg.com/@supabase/supabase-js@2' not in h:
    raise SystemExit("O carregamento alternativo do Supabase não foi aplicado.")

# Replace startApp completely so it never references removed auth controls.
new_start_app = """async function startApp(){
 try{
  DATA.forEach(x=>{let o=document.createElement('option');o.value=x.date;o.textContent=fmt(x.date);$('datepick').append(o)});
  $('datepick').value=selected;
  $('datepick').onchange=e=>{selected=e.target.value;renderHome()};
  document.querySelectorAll('.nav button').forEach(b=>b.onclick=()=>tab(b.dataset.tab));

  const authForm=$('authForm');
  if(authForm)authForm.addEventListener('submit',authSubmit);

  const saveButton=$('saveprofile');
  if(saveButton)saveButton.onclick=async()=>{
   if(!currentUser)return;
   const name=$('name').value.trim();
   if(name.length<2){alert('Informe um nome com pelo menos 2 caracteres.');return;}
   const {data,error}=await supabase.from('profiles').update({full_name:name}).eq('id',currentUser.id).select('id,full_name,created_at').single();
   if(error){alert('Não foi possível salvar seu perfil: '+error.message);return;}
   currentProfile=data;renderStats();await renderCommunity();
   saveButton.textContent='Perfil salvo ✓';setTimeout(()=>saveButton.textContent='Salvar meu perfil',1800);
  };

  const logoutButton=$('logoutBtn');
  if(logoutButton)logoutButton.onclick=async()=>{
   if(!confirm('Ao sair, este perfil anônimo não poderá ser recuperado. Deseja continuar?'))return;
   const {error}=await supabase.auth.signOut();
   if(error)alert('Não foi possível sair: '+error.message);
  };

  const config=window.CORAM_SUPABASE_CONFIG||{};
  if(!config.url||!config.anonKey){
   showAuthGate('O serviço de acesso ainda não está configurado. Tente novamente mais tarde.','error');return;
  }
  try{
   await window.CORAM_SUPABASE_SDK_READY;
  }catch(sdkError){
   throw new Error('Não foi possível carregar a biblioteca de autenticação. Verifique sua conexão e atualize a página. '+(sdkError?.message||''));
  }
  if(!window.supabase?.createClient)throw new Error('A biblioteca foi carregada, mas não disponibilizou createClient.');

  supabase=window.supabase.createClient(config.url,config.anonKey,{
   auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:false}
  });

  supabase.auth.onAuthStateChange((event)=>{
   if(event==='SIGNED_OUT'){
    currentUser=null;currentProfile=null;done=[];earnedBadgeCodes=[];
    setAuthMode();showAuthGate();
   }
  });

  const {data,error}=await supabase.auth.getSession();
  if(error)throw error;
  if(data?.session?.user){
   $('authName').value=data.session.user.user_metadata?.full_name||'';
   await loadAccount(data.session.user);
  }else{
   setAuthMode();showAuthGate();
  }
 }catch(err){
  console.error('Falha ao inicializar Plano Bíblico Coram Deo:',err);
  showAuthGate('Não foi possível iniciar o acesso. Atualize a página e tente novamente. Detalhe: '+(err?.message||'erro desconhecido'),'error');
 }
}
startApp();
"""
h, replaced = re.subn(r"async function startApp\(\)\s*\{.*?\n\}\s*\nstartApp\(\);",
                      lambda _: new_start_app, h, count=1, flags=re.S)
if replaced != 1:
    raise SystemExit("Não encontrei o bloco startApp para corrigir.")
if "$('authSwitch')" in h:
    raise SystemExit("Ainda existe referência ao botão de cadastro removido.")
if "$('authNameWrap')" in h:
    raise SystemExit("Ainda existe referência ao container de nome antigo.")

p.write_text(h, encoding="utf-8")
print("Tela de entrada simplificada para nome e botão Entrar.")
