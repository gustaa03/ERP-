@echo off
echo ========================================
echo    CONFIGURACAO DO GIT PARA MINI ERP
echo ========================================
echo.

echo Verificando se o Git esta instalado...
git --version
if %errorlevel% neq 0 (
    echo.
    echo ERRO: Git nao encontrado!
    echo.
    echo Para instalar o Git:
    echo 1. Acesse: https://git-scm.com/download/win
    echo 2. Baixe e instale o Git
    echo 3. Reinicie o terminal
    echo 4. Execute este script novamente
    echo.
    pause
    exit /b 1
)

echo.
echo Git encontrado! Continuando...
echo.

echo Configurando Git...
set /p nome="Digite seu nome completo: "
set /p email="Digite seu email: "

git config --global user.name "%nome%"
git config --global user.email "%email%"

echo.
echo Inicializando repositorio Git...
git init

echo.
echo Adicionando arquivos...
git add .

echo.
echo Fazendo commit inicial...
git commit -m "Initial commit: MINI ERP System"

echo.
echo Conectando ao GitHub...
git remote add origin https://github.com/gustaa03/ERP-.git

echo.
echo Renomeando branch para main...
git branch -M main

echo.
echo Fazendo push para o GitHub...
git push -u origin main

echo.
echo ========================================
echo    CONFIGURACAO CONCLUIDA!
echo ========================================
echo.
echo Seu codigo foi enviado para:
echo https://github.com/gustaa03/ERP-.git
echo.
echo Para futuras atualizacoes, use:
echo git add .
echo git commit -m "sua mensagem"
echo git push
echo.
pause
