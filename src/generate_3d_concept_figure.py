import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import os
import shutil

# Configuración estética profesional
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#333333'
plt.rcParams['axes.linewidth'] = 0.8

# 1. Definición del Terreno Andino Sintético (Valle en V con gradiente escarpado)
# Coordenadas en kilómetros relativos a la estación
x = np.linspace(-12, 12, 120)  # Eje transversal al valle (Oeste - Este)
y = np.linspace(-12, 12, 120)  # Eje longitudinal del valle (Sur - Norte)
X, Y = np.meshgrid(x, y)

# Relieve: fondo de valle a ~800 msnm, cumbres a ~2800 msnm
Z = 800.0 + 1900.0 * (1.0 - np.exp(-(X / 5.5)**2)) + 120.0 * np.sin(Y / 3.0) + 15.0 * Y

# Ubicación de la Estación Pluviométrica SENAMHI (Fondo de valle)
st_x, st_y = 1.2, -0.5
st_z = 800.0 + 1900.0 * (1.0 - np.exp(-(st_x / 5.5)**2)) + 120.0 * np.sin(st_y / 3.0) + 15.0 * st_y  # ~880 msnm

# Paso de malla satelital (ej. CHIRPS ~ 5.5 km o IMERG ~ 6.0 km de escala)
dx = 6.0
dy = 6.0

# 9 Nodos de la Ventana 3x3 centrada en el nodo satelital más cercano (0, 0)
grid_i = np.array([-1, 0, 1])
grid_j = np.array([-1, 0, 1])
node_coords = []
for gi in grid_i:
    for gj in grid_j:
        nx = gj * dx
        ny = gi * dy
        nz = 800.0 + 1900.0 * (1.0 - np.exp(-(nx / 5.5)**2)) + 120.0 * np.sin(ny / 3.0) + 15.0 * ny
        node_coords.append((nx, ny, nz, gi, gj))

# Cálculo de ponderaciones físicas:
# L_h = 6.0 km, L_z = 165 m (tolerancia vertical de isocota)
L_h = 6.0
L_z = 250.0  # ligeramente ampliado para visualización clara de contraste

weights_z = []
weights_tot = []
for (nx, ny, nz, gi, gj) in node_coords:
    d_horiz = np.hypot(nx - st_x, ny - st_y)
    d_vert = abs(nz - st_z)
    wh = np.exp(-0.5 * (d_horiz / L_h)**2)
    wz = np.exp(-0.5 * (d_vert / L_z)**2)
    weights_z.append(wz)
    weights_tot.append(wh * wz)

weights_tot = np.array(weights_tot)
weights_tot /= weights_tot.sum()

# Crear Figura con 2 Paneles de Alta Calidad
fig = plt.figure(figsize=(16, 7.5), dpi=300)

# ==========================================
# PANEL A: VISTA 3D PERSPECTIVA DEL RELIEVE
# ==========================================
ax1 = fig.add_subplot(1, 2, 1, projection='3d')

# Superficie del terreno con mapa de colores topográfico
surf = ax1.plot_surface(X, Y, Z, cmap=cm.terrain, alpha=0.75,
                       rstride=2, cstride=2, linewidth=0, antialiased=True, vmin=600, vmax=3000)

# Curvas de nivel proyectadas en la base
ax1.contour(X, Y, Z, zdir='z', offset=400, cmap='terrain', alpha=0.5, levels=12)

# Plano translúcido de la "Banda Isocota" (Altitud de la estación +/- L_z)
X_band = np.array([[-12, 12], [-12, 12]])
Y_band = np.array([[-12, -12], [12, 12]])
Z_band_low = np.full_like(X_band, st_z - 150)
Z_band_high = np.full_like(X_band, st_z + 150)
ax1.plot_surface(X_band, Y_band, Z_band_low, color='cyan', alpha=0.12)
ax1.plot_surface(X_band, Y_band, Z_band_high, color='cyan', alpha=0.12)

# Trazar la Malla Satelital (Líneas que conectan los 9 nodos en el plano XY)
for gi in grid_i:
    y_line = gi * dy
    ax1.plot([-dx, dx], [y_line, y_line], [450, 450], color='#2b2b2b', linestyle='--', linewidth=1.2)
for gj in grid_j:
    x_line = gj * dx
    ax1.plot([x_line, x_line], [-dy, dy], [450, 450], color='#2b2b2b', linestyle='--', linewidth=1.2)

# Graficar los 9 Nodos Satelitales sobre el terreno real
for idx, (nx, ny, nz, gi, gj) in enumerate(node_coords):
    w = weights_tot[idx]
    
    # Línea vertical desde el plano base hasta la superficie
    ax1.plot([nx, nx], [ny, ny], [450, nz], color='#555555', linestyle=':', linewidth=1.1, alpha=0.8)
    
    # Color y tamaño según el peso asignado por el operador híbrido
    if w > 0.08:
        c = '#00e676'  # Verde brillante (Nodo de valle, altísima afinidad)
        size = 180
        if (gi, gj) == (0, 0):
            label_txt = f"Nodo Central (0,0)\nw={w*100:.0f}%\nZ={nz:.0f}m (Valle)"
            ax1.text(nx - 2.8, ny - 1.8, nz + 260, label_txt, fontsize=7.5, fontweight='bold', color='#003300',
                     bbox=dict(boxstyle='round,pad=0.25', facecolor='#e8f5e9', edgecolor='#00c853', alpha=0.95))
        elif (gi, gj) == (1, 0):
            label_txt = f"Nodo (1,0) Norte\nw={w*100:.0f}%\nZ={nz:.0f}m (Valle)"
            ax1.text(nx - 1.0, ny + 1.5, nz + 240, label_txt, fontsize=7.5, fontweight='bold', color='#003300',
                     bbox=dict(boxstyle='round,pad=0.25', facecolor='#e8f5e9', edgecolor='#00c853', alpha=0.95))
        elif (gi, gj) == (-1, 0):
            label_txt = f"Nodo (-1,0) Sur\nw={w*100:.0f}%\nZ={nz:.0f}m (Valle)"
            ax1.text(nx - 1.0, ny - 2.2, nz + 240, label_txt, fontsize=7.5, fontweight='bold', color='#003300',
                     bbox=dict(boxstyle='round,pad=0.25', facecolor='#e8f5e9', edgecolor='#00c853', alpha=0.95))
    else:
        c = '#ff1744'  # Rojo (Cumbre/Ladera alta, descartado topográficamente)
        size = 90
        # Solo etiquetar algunos nodos altos representativos para evitar saturar el gráfico 3D
        if (gi, gj) in [(-1, 0), (1, 1), (-1, -1), (0, 1)]:
            label_txt = f"Cumbre ({gi},{gj})\nw=0%\nZ={nz:.0f}m"
            ax1.text(nx, ny + 0.8, nz + 180, label_txt, fontsize=7, color='#b71c1c',
                     bbox=dict(boxstyle='round,pad=0.2', facecolor='#ffebee', edgecolor='#ff1744', alpha=0.9))
        
    ax1.scatter([nx], [ny], [nz], s=size, color=c, edgecolors='black', linewidth=1.3, zorder=10)

# Resaltar la Celda de 4 Nodos Bilineales (la celda inferior derecha donde cae la estación)
# Nodos: (0,0), (6,0), (0,-6), (6,-6)
poly_x = [0, dx, dx, 0, 0]
poly_y = [0, 0, -dy, -dy, 0]
poly_z = [455, 455, 455, 455, 455]
ax1.plot(poly_x, poly_y, poly_z, color='#ff6f00', linewidth=3.0, linestyle='-', label='Celda Bilineal 4 Nodos')

# Graficar la Estación SENAMHI (Estrella dorada con halo)
ax1.scatter([st_x], [st_y], [st_z], s=340, color='#ffd600', edgecolors='black', linewidth=1.8, marker='*', zorder=20, label='Estación SENAMHI')
ax1.plot([st_x, st_x], [st_y, st_y], [450, st_z], color='#ff6f00', linestyle='-', linewidth=2.0)
ax1.text(st_x + 1.2, st_y + 0.5, st_z + 380, f"★ Estación SENAMHI\nZ={st_z:.0f} msnm", fontsize=8.5, fontweight='bold', color='#bf360c',
         bbox=dict(boxstyle='round,pad=0.3', facecolor='#fff9c4', edgecolor='#f57f17', alpha=0.95))

ax1.set_xlim(-12, 12)
ax1.set_ylim(-12, 12)
ax1.set_zlim(400, 3100)
ax1.set_title("A. Perspectiva 3D: Ventana Focal 3×3 y Relieve Andino\n(Malla Satelital nativa muestreada sobre el DEM)", fontsize=11, fontweight='bold', pad=12)
ax1.set_xlabel("Distancia X (km) [Oeste - Este]", fontsize=8, labelpad=8)
ax1.set_ylabel("Distancia Y (km) [Sur - Norte]", fontsize=8, labelpad=8)
ax1.set_zlabel("Altitud DEM (msnm)", fontsize=8, labelpad=8)
ax1.view_init(elev=30, azim=-62)

ax1.set_xlim(-12, 12)
ax1.set_ylim(-12, 12)
ax1.set_zlim(400, 3100)
ax1.set_title("A. Perspectiva 3D: Ventana Focal 3×3 y Relieve Andino\n(Malla Satelital muestreada sobre el DEM)", fontsize=11, fontweight='bold', pad=12)
ax1.set_xlabel("Distancia X (km) [Oeste - Este]", fontsize=8, labelpad=8)
ax1.set_ylabel("Distancia Y (km) [Sur - Norte]", fontsize=8, labelpad=8)
ax1.set_zlabel("Altitud DEM (msnm)", fontsize=8, labelpad=8)
ax1.view_init(elev=28, azim=-55)

# ==========================================
# PANEL B: PERFIL DE CORTE TRANSVERSAL 2D (Z vs X)
# ==========================================
ax2 = fig.add_subplot(1, 2, 2)

# Perfil del terreno en Y = 0 (corte transversal del valle)
x_prof = np.linspace(-12, 12, 300)
z_prof = 800.0 + 1900.0 * (1.0 - np.exp(-(x_prof / 5.5)**2)) + 120.0 * np.sin(0 / 3.0)

# Relleno del relieve
ax2.plot(x_prof, z_prof, color='#2e7d32', linewidth=2.5, label='Perfil Topográfico Real (DEM)')
ax2.fill_between(x_prof, z_prof, 600, color='#c8e6c9', alpha=0.45)

# Franja de Tolerancia Isocota (Z_estación +/- L_z)
ax2.axhspan(st_z - 165, st_z + 165, color='#80deea', alpha=0.35, label=r'Banda Isocota Efectiva ($Z_{est} \pm 165\text{ m}$)')
ax2.axhline(st_z, color='#00838f', linestyle='--', linewidth=1.2, alpha=0.8)

# Posición de la Estación en el corte
ax2.scatter([st_x], [st_z], s=280, color='#ffd600', edgecolors='black', linewidth=1.5, marker='*', zorder=10, label=f'Estación SENAMHI (Z={st_z:.0f} m)')

# Nodos satelitales a lo largo de este corte (X = -6, 0, +6)
for nx in [-6.0, 0.0, 6.0]:
    nz = 800.0 + 1900.0 * (1.0 - np.exp(-(nx / 5.5)**2))
    d_vert = abs(nz - st_z)
    d_horiz = abs(nx - st_x)
    wz = np.exp(-0.5 * (d_vert / 250.0)**2)
    wh = np.exp(-0.5 * (d_horiz / 6.0)**2)
    wt = wh * wz
    
    # Dibujar nodo
    if wt > 0.2:
        c = '#00c853'
        status = "ACEPTADO (Valle)"
    else:
        c = '#d50000'
        status = "PENALIZADO (Cumbre)"
        
    ax2.scatter([nx], [nz], s=130, color=c, edgecolors='black', linewidth=1.2, zorder=8)
    ax2.plot([nx, nx], [600, nz], color='gray', linestyle=':', linewidth=1)
    
    # Cuadro informativo
    ax2.annotate(
        f"Nodo X={nx:+.0f}km\nZ={nz:.0f} m\n$\\Delta Z={d_vert:.0f}$ m\n{status}\nPeso Topo={wz*100:.1f}%",
        xy=(nx, nz), xytext=(nx, nz + 320 if nz < 2000 else nz - 450),
        ha='center', fontsize=7.5,
        bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor=c, linewidth=1.3, alpha=0.95),
        arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0.1', color=c, lw=1.2)
    )

# Campana Gaussiana lateral de penalización topográfica
z_gauss = np.linspace(600, 2900, 200)
gauss_curve = np.exp(-0.5 * ((z_gauss - st_z) / 250.0)**2) * 3.5 - 11.5
ax2.plot(gauss_curve, z_gauss, color='#6a1b9a', linewidth=2.0, linestyle='-.', label='Función Filtro $W(Z) = \\exp(-\\Delta Z^2 / 2L_z^2)$')
ax2.fill_betweenx(z_gauss, -11.5, gauss_curve, color='#e1bee7', alpha=0.4)

ax2.set_xlim(-12, 12)
ax2.set_ylim(600, 3100)
ax2.set_title("B. Corte Transversal: Mecanismo de Penalización Orográfica\n(El filtro gaussiano descarta cumbres aunque estén cerca en el plano horizontal)", fontsize=11, fontweight='bold', pad=12)
ax2.set_xlabel("Distancia Horizontal X respecto al centro del valle (km)", fontsize=9)
ax2.set_ylabel("Altitud (msnm)", fontsize=9)
ax2.grid(True, linestyle='--', alpha=0.5)
ax2.legend(loc='upper right', fontsize=8, framealpha=0.95)

plt.tight_layout()

# Guardar figura
out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports", "paper_figures")
os.makedirs(out_dir, exist_ok=True)
out_png = os.path.join(out_dir, "fig_explicativa_hibrido_3d.png")
plt.savefig(out_png, dpi=300)
plt.close()

# Copiar también al directorio de artefactos para acceso directo
artifact_dir = r"C:\Users\User\.gemini\antigravity\brain\86d2be7e-fbf9-4f8d-bdda-9d40375860d3"
artifact_png = os.path.join(artifact_dir, "fig_explicativa_hibrido_3d.png")
shutil.copy(out_png, artifact_png)

print(f"FIGURA GENERADA EXITOSAMENTE EN:")
print(f"1. {out_png}")
print(f"2. {artifact_png}")
