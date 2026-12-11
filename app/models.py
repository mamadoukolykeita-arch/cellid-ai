"""Modèle de données MySQL de CELL-ID AI (SQLAlchemy)."""
from datetime import datetime

from sqlalchemy import (
    DECIMAL,
    BigInteger,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Utilisateur(Base):
    __tablename__ = "utilisateur"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    mot_de_passe_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(
        Enum("utilisateur", "administrateur", name="role_enum"), nullable=False, default="utilisateur"
    )
    cree_le: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    analyses: Mapped[list["Analyse"]] = relationship(back_populates="utilisateur")


class Individu(Base):
    __tablename__ = "individu"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code_anonyme: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    origine_donnees: Mapped[str] = mapped_column(
        Enum("synthetique", "public", "laboratoire_autorise", name="origine_enum"),
        nullable=False,
        default="synthetique",
    )
    cree_le: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    echantillons: Mapped[list["Echantillon"]] = relationship(
        back_populates="individu", cascade="all, delete-orphan"
    )


class Echantillon(Base):
    __tablename__ = "echantillon"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    individu_id: Mapped[int] = mapped_column(ForeignKey("individu.id", ondelete="CASCADE"), nullable=False)
    type_tissu: Mapped[str] = mapped_column(
        Enum("joue", "sang", "salive", "peau", "cheveu", "autre", name="tissu_enum"), nullable=False
    )
    date_collecte: Mapped[datetime | None] = mapped_column(Date, nullable=True)

    individu: Mapped[Individu] = relationship(back_populates="echantillons")
    profils: Mapped[list["Profil"]] = relationship(back_populates="echantillon", cascade="all, delete-orphan")


class Profil(Base):
    __tablename__ = "profil"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    echantillon_id: Mapped[int] = mapped_column(
        ForeignKey("echantillon.id", ondelete="CASCADE"), nullable=False
    )
    nom: Mapped[str] = mapped_column(String(120), nullable=False)
    qualite: Mapped[float | None] = mapped_column(DECIMAL(5, 2), nullable=True)
    importe_par: Mapped[int | None] = mapped_column(
        ForeignKey("utilisateur.id", ondelete="SET NULL"), nullable=True
    )
    cree_le: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    echantillon: Mapped[Echantillon] = relationship(back_populates="profils")
    genotypes: Mapped[list["Genotype"]] = relationship(
        back_populates="profil", cascade="all, delete-orphan", order_by="Genotype.locus_id"
    )


class Locus(Base):
    __tablename__ = "locus"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nom: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    chromosome: Mapped[int] = mapped_column(Integer, nullable=False)
    allele_min: Mapped[float] = mapped_column(DECIMAL(5, 1), nullable=False)
    allele_max: Mapped[float] = mapped_column(DECIMAL(5, 1), nullable=False)

    frequences: Mapped[list["FrequenceAllelique"]] = relationship(
        back_populates="locus", cascade="all, delete-orphan"
    )


class FrequenceAllelique(Base):
    __tablename__ = "frequence_allelique"
    __table_args__ = (
        UniqueConstraint("locus_id", "allele", "population", name="uq_freq"),
        Index("idx_freq_pop", "population", "locus_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    locus_id: Mapped[int] = mapped_column(ForeignKey("locus.id", ondelete="CASCADE"), nullable=False)
    allele: Mapped[float] = mapped_column(DECIMAL(5, 1), nullable=False)
    frequence: Mapped[float] = mapped_column(DECIMAL(10, 8), nullable=False)
    population: Mapped[str] = mapped_column(String(80), nullable=False, default="Europe (norSTR 2023)")
    source: Mapped[str] = mapped_column(String(200), nullable=False, default="norSTR / CRAN")

    locus: Mapped[Locus] = relationship(back_populates="frequences")


class Genotype(Base):
    __tablename__ = "genotype"
    __table_args__ = (UniqueConstraint("profil_id", "locus_id", name="uq_profil_locus"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profil_id: Mapped[int] = mapped_column(ForeignKey("profil.id", ondelete="CASCADE"), nullable=False)
    locus_id: Mapped[int] = mapped_column(ForeignKey("locus.id"), nullable=False)
    allele1: Mapped[float | None] = mapped_column(DECIMAL(5, 1), nullable=True)
    allele2: Mapped[float | None] = mapped_column(DECIMAL(5, 1), nullable=True)
    raw: Mapped[str | None] = mapped_column(String(60), nullable=True)
    statut: Mapped[str] = mapped_column(
        Enum("complet", "allele_manquant", "echec", "mixte", name="statut_gt_enum"),
        nullable=False,
        default="complet",
    )

    profil: Mapped[Profil] = relationship(back_populates="genotypes")
    locus: Mapped[Locus] = relationship()


class Analyse(Base):
    __tablename__ = "analyse"
    __table_args__ = (Index("idx_analyse_date", "cree_le"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profil_a_id: Mapped[int] = mapped_column(ForeignKey("profil.id"), nullable=False)
    profil_b_id: Mapped[int] = mapped_column(ForeignKey("profil.id"), nullable=False)
    utilisateur_id: Mapped[int | None] = mapped_column(
        ForeignKey("utilisateur.id", ondelete="SET NULL"), nullable=True
    )
    loci_compares: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    divergences: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    log10_lr: Mapped[float] = mapped_column(DECIMAL(12, 4), nullable=False, default=0)
    probabilite_posteriori: Mapped[float | None] = mapped_column(DECIMAL(7, 4), nullable=True)
    verdict: Mapped[str] = mapped_column(String(40), nullable=False)
    verdict_libelle: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    classe_ia: Mapped[str | None] = mapped_column(String(30), nullable=True)
    confiance_ia: Mapped[float | None] = mapped_column(DECIMAL(5, 2), nullable=True)
    population: Mapped[str] = mapped_column(String(80), nullable=False, default="Europe (norSTR 2023)")
    cree_le: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    profil_a: Mapped[Profil] = relationship(foreign_keys=[profil_a_id])
    profil_b: Mapped[Profil] = relationship(foreign_keys=[profil_b_id])
    utilisateur: Mapped[Utilisateur | None] = relationship(back_populates="analyses")
    resultats: Mapped[list["ResultatLocus"]] = relationship(
        back_populates="analyse", cascade="all, delete-orphan"
    )
    anomalies: Mapped[list["Anomalie"]] = relationship(
        back_populates="analyse", cascade="all, delete-orphan"
    )


class ResultatLocus(Base):
    __tablename__ = "resultat_locus"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    analyse_id: Mapped[int] = mapped_column(ForeignKey("analyse.id", ondelete="CASCADE"), nullable=False)
    locus_id: Mapped[int] = mapped_column(ForeignKey("locus.id"), nullable=False)
    statut: Mapped[str] = mapped_column(
        Enum("concordant", "compatible", "divergent", "mixte", "sans_donnee", name="statut_res_enum"),
        nullable=False,
    )
    allele_a: Mapped[str] = mapped_column(String(30), nullable=False, default="")
    allele_b: Mapped[str] = mapped_column(String(30), nullable=False, default="")
    log10_lr: Mapped[float] = mapped_column(DECIMAL(10, 4), nullable=False, default=0)

    analyse: Mapped[Analyse] = relationship(back_populates="resultats")
    locus: Mapped[Locus] = relationship()


class Anomalie(Base):
    __tablename__ = "anomalie"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    analyse_id: Mapped[int] = mapped_column(ForeignKey("analyse.id", ondelete="CASCADE"), nullable=False)
    type: Mapped[str] = mapped_column(
        Enum(
            "perte_allele",
            "melange",
            "divergence",
            "parente",
            "donnees_insuffisantes",
            name="anomalie_enum",
        ),
        nullable=False,
    )
    gravite: Mapped[str] = mapped_column(
        Enum("info", "attention", "critique", name="gravite_enum"), nullable=False, default="attention"
    )
    message: Mapped[str] = mapped_column(String(400), nullable=False)

    analyse: Mapped[Analyse] = relationship(back_populates="anomalies")


class JournalAudit(Base):
    __tablename__ = "journal_audit"

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True
    )
    utilisateur_id: Mapped[int | None] = mapped_column(
        ForeignKey("utilisateur.id", ondelete="SET NULL"), nullable=True
    )
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    date_action: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
