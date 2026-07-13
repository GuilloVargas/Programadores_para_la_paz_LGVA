# ============================================================
# LIMPIEZA DE ARCHIVOS INCORRECTOS — Programadores para la Paz
# Ejecutar desde: C:\Users\Guillo68\Downloads\Log PPP
# ============================================================

Write-Host "======================================================" -ForegroundColor Cyan
Write-Host " LIMPIEZA DE ARCHIVOS INCORRECTOS" -ForegroundColor Cyan
Write-Host " Programadores para la Paz — LGVA" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""

# ── CARPETAS DE CALIFICACIONES CON itemids INCORRECTOS ────────────────────────
$carpetas_califs = @(
    "califs_modulo4",
    "califs_modulo5",
    "califs_modulo6"
)

Write-Host "--- Eliminando carpetas de calificaciones incorrectas ---" -ForegroundColor Yellow
foreach ($carpeta in $carpetas_califs) {
    if (Test-Path $carpeta) {
        Remove-Item -Recurse -Force $carpeta
        Write-Host "  ✅ Eliminada: $carpeta" -ForegroundColor Green
    } else {
        Write-Host "  ⚠️  No encontrada: $carpeta" -ForegroundColor Gray
    }
}

# ── SCRIPTS ANTIGUOS ──────────────────────────────────────────────────────────
$scripts_viejos = @(
    "csv_moodle_a_excel.py",
    "descargar_logs_moodle.py",
    "prueba.py"
)

Write-Host ""
Write-Host "--- Eliminando scripts antiguos ---" -ForegroundColor Yellow
foreach ($script in $scripts_viejos) {
    if (Test-Path $script) {
        Remove-Item -Force $script
        Write-Host "  ✅ Eliminado: $script" -ForegroundColor Green
    } else {
        Write-Host "  ⚠️  No encontrado: $script" -ForegroundColor Gray
    }
}

# ── VERIFICAR LO QUE QUEDA ───────────────────────────────────────────────────
Write-Host ""
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host " ARCHIVOS Y CARPETAS QUE QUEDAN:" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan

Write-Host ""
Write-Host "📁 Carpetas de LOGS (correctas):" -ForegroundColor Green
$logs = @("logs_modulo1","logs_modulo2","logs_modulo3","logs_modulo4","logs_modulo5","logs_modulo6")
foreach ($l in $logs) {
    if (Test-Path $l) {
        $count = (Get-ChildItem $l -Filter "*.csv").Count
        Write-Host "  ✅ $l ($count archivos CSV)" -ForegroundColor Green
    } else {
        Write-Host "  ❌ $l — NO EXISTE" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "📁 Carpetas de CALIFICACIONES (correctas):" -ForegroundColor Green
$califs = @("califs_modulo1","califs_modulo2","califs_modulo3")
foreach ($c in $califs) {
    if (Test-Path $c) {
        $count = (Get-ChildItem $c -Filter "*.xlsx").Count
        Write-Host "  ✅ $c ($count archivos XLSX)" -ForegroundColor Green
    } else {
        Write-Host "  ❌ $c — NO EXISTE" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "📄 Scripts activos:" -ForegroundColor Green
$scripts_ok = @("descargar_logs_moodle1.py","descargar_calificaciones.py","convertir.py")
foreach ($s in $scripts_ok) {
    if (Test-Path $s) {
        Write-Host "  ✅ $s" -ForegroundColor Green
    } else {
        Write-Host "  ❌ $s — NO EXISTE" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host " Limpieza completada." -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
