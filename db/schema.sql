-- CELL-ID AI — schéma MySQL 8+ (généré depuis les modèles SQLAlchemy)
-- Données synthétiques et fréquences alléliques publiques uniquement.

CREATE DATABASE IF NOT EXISTS cell_id_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE cell_id_ai;

CREATE TABLE individu (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code_anonyme VARCHAR(40) NOT NULL, 
	origine_donnees ENUM('synthetique','public','laboratoire_autorise') NOT NULL, 
	cree_le DATETIME NOT NULL DEFAULT (now()), 
	PRIMARY KEY (id), 
	UNIQUE (code_anonyme)
);

CREATE TABLE locus (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	nom VARCHAR(20) NOT NULL, 
	chromosome INTEGER NOT NULL, 
	allele_min DECIMAL(5, 1) NOT NULL, 
	allele_max DECIMAL(5, 1) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (nom)
);

CREATE TABLE utilisateur (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	nom VARCHAR(100) NOT NULL, 
	email VARCHAR(150) NOT NULL, 
	mot_de_passe_hash VARCHAR(255) NOT NULL, 
	`role` ENUM('utilisateur','administrateur') NOT NULL, 
	cree_le DATETIME NOT NULL DEFAULT (now()), 
	PRIMARY KEY (id), 
	UNIQUE (email)
);

CREATE TABLE echantillon (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	individu_id INTEGER NOT NULL, 
	type_tissu ENUM('joue','sang','salive','peau','cheveu','autre') NOT NULL, 
	date_collecte DATE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(individu_id) REFERENCES individu (id) ON DELETE CASCADE
);

CREATE TABLE frequence_allelique (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	locus_id INTEGER NOT NULL, 
	allele DECIMAL(5, 1) NOT NULL, 
	frequence DECIMAL(10, 8) NOT NULL, 
	population VARCHAR(80) NOT NULL, 
	source VARCHAR(200) NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_freq UNIQUE (locus_id, allele, population), 
	FOREIGN KEY(locus_id) REFERENCES locus (id) ON DELETE CASCADE
);
CREATE INDEX idx_freq_pop ON frequence_allelique (population, locus_id);

CREATE TABLE journal_audit (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	utilisateur_id INTEGER, 
	action VARCHAR(120) NOT NULL, 
	details TEXT, 
	date_action DATETIME NOT NULL DEFAULT (now()), 
	PRIMARY KEY (id), 
	FOREIGN KEY(utilisateur_id) REFERENCES utilisateur (id) ON DELETE SET NULL
);

CREATE TABLE profil (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	echantillon_id INTEGER NOT NULL, 
	nom VARCHAR(120) NOT NULL, 
	qualite DECIMAL(5, 2), 
	importe_par INTEGER, 
	cree_le DATETIME NOT NULL DEFAULT (now()), 
	PRIMARY KEY (id), 
	FOREIGN KEY(echantillon_id) REFERENCES echantillon (id) ON DELETE CASCADE, 
	FOREIGN KEY(importe_par) REFERENCES utilisateur (id) ON DELETE SET NULL
);

CREATE TABLE analyse (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	profil_a_id INTEGER NOT NULL, 
	profil_b_id INTEGER NOT NULL, 
	utilisateur_id INTEGER, 
	loci_compares INTEGER NOT NULL, 
	divergences INTEGER NOT NULL, 
	log10_lr DECIMAL(12, 4) NOT NULL, 
	probabilite_posteriori DECIMAL(7, 4), 
	verdict VARCHAR(40) NOT NULL, 
	verdict_libelle VARCHAR(200) NOT NULL, 
	classe_ia VARCHAR(30), 
	confiance_ia DECIMAL(5, 2), 
	population VARCHAR(80) NOT NULL, 
	cree_le DATETIME NOT NULL DEFAULT (now()), 
	PRIMARY KEY (id), 
	FOREIGN KEY(profil_a_id) REFERENCES profil (id), 
	FOREIGN KEY(profil_b_id) REFERENCES profil (id), 
	FOREIGN KEY(utilisateur_id) REFERENCES utilisateur (id) ON DELETE SET NULL
);
CREATE INDEX idx_analyse_date ON analyse (cree_le);

CREATE TABLE genotype (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	profil_id INTEGER NOT NULL, 
	locus_id INTEGER NOT NULL, 
	allele1 DECIMAL(5, 1), 
	allele2 DECIMAL(5, 1), 
	raw VARCHAR(60), 
	statut ENUM('complet','allele_manquant','echec','mixte') NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_profil_locus UNIQUE (profil_id, locus_id), 
	FOREIGN KEY(profil_id) REFERENCES profil (id) ON DELETE CASCADE, 
	FOREIGN KEY(locus_id) REFERENCES locus (id)
);

CREATE TABLE anomalie (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	analyse_id INTEGER NOT NULL, 
	type ENUM('perte_allele','melange','divergence','parente','donnees_insuffisantes') NOT NULL, 
	gravite ENUM('info','attention','critique') NOT NULL, 
	message VARCHAR(400) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(analyse_id) REFERENCES analyse (id) ON DELETE CASCADE
);

CREATE TABLE resultat_locus (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	analyse_id INTEGER NOT NULL, 
	locus_id INTEGER NOT NULL, 
	statut ENUM('concordant','compatible','divergent','mixte','sans_donnee') NOT NULL, 
	allele_a VARCHAR(30) NOT NULL, 
	allele_b VARCHAR(30) NOT NULL, 
	log10_lr DECIMAL(10, 4) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(analyse_id) REFERENCES analyse (id) ON DELETE CASCADE, 
	FOREIGN KEY(locus_id) REFERENCES locus (id)
);
