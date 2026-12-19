import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = "resultats"
OUT = f"{R}/graphiques"
os.makedirs(OUT, exist_ok=True)

def read(name):
    with open(f"{R}/{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

# 1. Chiffre d'affaires par catégorie
d = read("categories")
plt.figure(figsize=(9, 5))
plt.barh([r["category"] for r in d][::-1], [float(r["chiffre_affaires"]) / 1e6 for r in d][::-1])
plt.xlabel("Chiffre d'affaires (millions BRL)")
plt.title("Top 10 des catégories par chiffre d'affaires")
plt.tight_layout(); plt.savefig(f"{OUT}/1_categories.png", dpi=150); plt.close()

# 2. Chiffre d'affaires par État du client
d = read("etats")
plt.figure(figsize=(8, 5))
plt.bar([r["customer_state"] for r in d], [float(r["chiffre_affaires"]) / 1e6 for r in d])
plt.ylabel("Chiffre d'affaires (millions BRL)")
plt.title("Top 10 des États par chiffre d'affaires")
plt.tight_layout(); plt.savefig(f"{OUT}/2_etats.png", dpi=150); plt.close()

# 3. Évolution mensuelle
d = read("mensuel")
labels = [f"{r['year']}-{int(r['month']):02d}" for r in d]
plt.figure(figsize=(11, 5))
plt.plot(labels, [float(r["chiffre_affaires"]) / 1e6 for r in d], marker="o")
plt.xticks(range(0, len(labels), 3), labels[::3], rotation=45)
plt.ylabel("Chiffre d'affaires (millions BRL)")
plt.title("Évolution mensuelle du chiffre d'affaires")
plt.grid(alpha=0.3)
plt.tight_layout(); plt.savefig(f"{OUT}/3_mensuel.png", dpi=150); plt.close()

# 4. Statuts des commandes
d = read("statuts")
plt.figure(figsize=(6, 6))
plt.pie([int(r["nb_commandes"]) for r in d], labels=[r["order_status"] for r in d], autopct="%1.1f%%")
plt.title("Répartition des commandes par statut")
plt.tight_layout(); plt.savefig(f"{OUT}/4_statuts.png", dpi=150); plt.close()

# 5. Modes de paiement
d = read("paiements")
plt.figure(figsize=(7, 5))
plt.bar([r["payment_type"] for r in d], [int(r["nb"]) for r in d])
plt.ylabel("Nombre de commandes")
plt.title("Modes de paiement")
plt.tight_layout(); plt.savefig(f"{OUT}/5_paiements.png", dpi=150); plt.close()

print("5 graphiques créés dans", OUT)