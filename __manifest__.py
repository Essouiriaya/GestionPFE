# -*- coding: utf-8 -*-
{
    'name': 'Gestion des Projets de Fin d\'Études (PFE)',
    'version': '1.0',
    'summary': 'Gère le cycle de vie complet des PFE, de la proposition à la soutenance.',
    'description': """
        Gestion Intégrée du Cycle de Vie des PFE – Module Odoo
        ========================================================

        Le projet consiste à développer un module Odoo complet dédié à la gestion du Projet de Fin d’Études (PFE) au sein d’un établissement d’enseignement supérieur.
        Ce module couvre l’ensemble du cycle de vie d’un PFE, depuis la proposition du sujet jusqu’à la soutenance et l’archivage final, en passant par la gestion des acteurs, l’affectation des encadrants et la planification automatisée des soutenances.

        Objectif général
        ----------------
        Créer une plateforme numérique centralisée permettant :
        - d'automatiser et de sécuriser la gestion des PFE ;
        - d'améliorer la collaboration entre étudiant, encadrant et administration ;
        - de réduire les tâches manuelles redondantes (affectations, planning, documents) ;
        - de fournir une traçabilité complète du processus.

        Acteurs du système
        ------------------
        1. Étudiant : Propose un sujet, suit son avancement, consulte son planning.
        2. Encadrant : Supervise le travail, valide les jalons, participe au jury.
        3. Administration : Gère les entités, valide les sujets, affecte les encadrants, planifie les soutenances et génère les documents officiels.

        Fonctionnalités principales
        ---------------------------
        - Gestion des entités (Étudiants, Encadrants, Entreprises, PFE, Filières, Départements, Salles).
        - Proposition et enregistrement du sujet (par l'étudiant ou l'encadrant).
        - Affectation de l'encadrant (automatique ou manuelle).
        - Suivi de l'avancement du PFE avec validation de jalons.
        - Planification automatique des soutenances (Génération du planning) :
            - Détermination automatique de l'horaire et de la salle.
            - Constitution automatique du jury (encadrant + 2 professeurs du même département).
            - Respect des contraintes (pas de conflits d'horaire pour les professeurs ou les salles).
        - Génération automatique des documents officiels (Planning PDF, Convocations, PV).
        - Sécurité et accès basés sur les rôles (Étudiant, Encadrant, Administration).
        - Tableaux de bord interactifs pour suivre l'avancement global.
            """,
    'author': 'Essouiri Aya & El-Khamlichi Nada',
    'category': 'Education',
    'license': 'LGPL-3',
    
    'depends': ['base', 'mail'],
    
    'data': [
        # Fichiers de sécurité 
        'security/pfe_security.xml',
        'security/ir.model.access.csv',
        
        'wizard/planning_wizard_views.xml',

        # Vues pour chaque modèle
        'views/stage_views.xml',
        'views/departement_views.xml',
        'views/filiere_views.xml',
        'views/salle_views.xml',
        'views/enseignant_views.xml',
        'views/etudiant_views.xml',
        'views/entreprise_views.xml',
        
        # Définition des rapports
        'reports/pfe_reports.xml',

        # Templates pour les rapports
        'views/templates.xml',
        
    ],
    'demo': [],
    'installable': True,
    'application': True,
    'images': ['static/description/icon.png'],
}