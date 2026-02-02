# type:ignore
from odoo import models, fields, api
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class PlanningWizard(models.TransientModel):
    _name = 'gestion_pfe.planning.wizard'
    _description = 'Assistant de Planification des Soutenances'

    # Champs de configuration
    departement_id = fields.Many2one('gestion_pfe.departement', string='Département', required=True)
    date_debut = fields.Date(string='Date de début de la période', required=True, default=fields.Date.today)
    date_fin = fields.Date(string='Date de fin de la période', required=True)
    heure_debut = fields.Float(string='Heure de début (ex: 9.0)', required=True, default=9.0)
    heure_fin = fields.Float(string='Heure de fin (ex: 17.0)', required=True, default=17.0)
    duree_soutenance = fields.Float(string='Durée d\'une soutenance (en minutes)', required=True, default=45.0)
    
    salle_ids = fields.Many2many('gestion_pfe.salle', string='Salles disponibles', compute='_compute_data_from_departement', store=True)
    stage_ids = fields.Many2many('gestion_pfe.stage', string='PFE à planifier', compute='_compute_data_from_departement', store=True)

    # Champs pour suivre l'état de la planification
    current_date = fields.Date(string='Date en cours', default=lambda self: fields.Date.today())
    current_time = fields.Float(string='Heure en cours', default=9.0)

    # Champs calculés pour afficher les résultats dans l'onglet "Résultats"
    stages_planifies_ids = fields.Many2many('gestion_pfe.stage', string='Stages Planifiés', compute='_compute_results_stages')
    stages_non_planifies_ids = fields.Many2many('gestion_pfe.stage', string='Stages Non Planifiés', compute='_compute_results_stages')

    @api.depends('stage_ids')
    def _compute_results_stages(self):
        for record in self:
            record.stages_planifies_ids = record.stage_ids.filtered(lambda s: s.date_soutenance)
            record.stages_non_planifies_ids = record.stage_ids.filtered(lambda s: not s.date_soutenance)

    @api.depends('departement_id')
    def _compute_data_from_departement(self):
        """Calcule la liste des salles et des PFEs en fonction du département."""
        for record in self:
            if record.departement_id:
                record.salle_ids = self.env['gestion_pfe.salle'].search([('departement_id', '=', record.departement_id.id)])
                record.stage_ids = self.env['gestion_pfe.stage'].search([
                    ('statut', 'in', ['valide', 'en_cours', 'planifie']),
                    ('encadrant_departement_id', '=', record.departement_id.id)
                ])
            else:
                record.salle_ids = self.env['gestion_pfe.salle']
                record.stage_ids = self.env['gestion_pfe.stage']
    def action_planifier(self):
        self.ensure_one()
        
        stages_a_planifier = self.stage_ids.filtered(lambda s: not s.date_soutenance)
        if not stages_a_planifier:
            raise models.UserError("Tous les PFE de ce département sont déjà planifiés.")

        enseignants = self.env['gestion_pfe.enseignant'].search([('departement_id', '=', self.departement_id.id)])
        
        disponibilites_enseignants = {ens.id: [] for ens in enseignants}
        disponibilites_salles = {salle.id: [] for salle in self.salle_ids}

        current_date = self.date_debut
        current_time = self.heure_debut

        for stage in stages_a_planifier:
            planifie = False
            max_tentatives = (self.date_fin - self.date_debut).days * 10 
            
            while not planifie and max_tentatives > 0:
                max_tentatives -= 1
                # Créer le créneau horaire candidat
                debut_creneau = datetime.combine(current_date, datetime.min.time()) + timedelta(hours=current_time)
                fin_creneau = debut_creneau + timedelta(minutes=self.duree_soutenance)

                # 1. Trouver une salle disponible
                salle_dispo = None
                for salle in self.salle_ids:
                    if salle.id not in disponibilites_salles or all(not (debut_creneau < fin and fin_creneau > debut) for debut, fin in disponibilites_salles[salle.id]):
                        salle_dispo = salle
                        break
                
                if not salle_dispo:
                    self._avancer_creneau()
                    continue

                # 2. Constituer le jury
                encadrant = stage.encadrant_id
                if not encadrant:
                    _logger.warning(f"Le stage {stage.titre} n'a pas d'encadrant, il est ignoré.")
                    planifie = True # On le considère comme "traité" pour ne pas bloquer la boucle
                    break

                # Vérifier la disponibilité de l'encadrant
                if encadrant.id in disponibilites_enseignants and any(debut_creneau < fin and fin_creneau > debut for debut, fin in disponibilites_enseignants[encadrant.id]):
                    self._avancer_creneau()
                    continue
                
                # Trouver 2 autres rapporteurs
                rapporteurs = self.env['gestion_pfe.enseignant']
                autres_enseignants = enseignants - encadrant
                
                for ens in autres_enseignants:
                    if ens.id in disponibilites_enseignants and any(debut_creneau < fin and fin_creneau > debut for debut, fin in disponibilites_enseignants[ens.id]):
                        continue # Pas dispo
                    
                    rapporteurs |= ens
                    if len(rapporteurs) == 2:
                        break
                
                if len(rapporteurs) < 2:
                    self._avancer_creneau()
                    continue

                # 3. Si on a tout, on planifie !
                stage.write({
                    'date_soutenance': debut_creneau,
                    'salle_id': salle_dispo.id,
                    'jury_ids': [(6, 0, rapporteurs.ids)],
                    'statut': 'planifie'
                })
                
                # Mettre à jour les dispos
                disponibilites_salles.setdefault(salle_dispo.id, []).append((debut_creneau, fin_creneau))
                disponibilites_enseignants.setdefault(encadrant.id, []).append((debut_creneau, fin_creneau))


                for rapporteur in rapporteurs:
                    disponibilites_enseignants.setdefault(rapporteur.id, []).append((debut_creneau, fin_creneau))
                
                planifie = True
                _logger.info(f"Planifié : {stage.titre} le {debut_creneau} dans la salle {salle_dispo.name}")
                
                # Avancer au créneau suivant pour le stage suivant
                self._avancer_creneau()

            if not planifie:
                _logger.error(f"Impossible de planifier le stage : {stage.titre}.")

        # On récupère la liste des PFE qui viennent d'être planifiés
        stages_planifies = self.stage_ids.filtered(lambda s: s.date_soutenance)
        
        if not stages_planifies:
             raise models.UserError("Aucun PFE n'a pu être planifié. Vérifiez les disponibilités des salles et des enseignants.")
        
        return self.env.ref('gestion_pfe.report_planning_pfe').report_action(
            stages_planifies,
            data={},
            config=False
        )


    def _avancer_creneau(self):
        self.ensure_one()
        current_time_obj = datetime.combine(datetime.min, datetime.min.time()) + timedelta(hours=self.current_time)
        current_time_obj += timedelta(minutes=self.duree_soutenance)
        
        if current_time_obj.hour + (current_time_obj.minute / 60.0) >= self.heure_fin:
            self.current_date = self.current_date + timedelta(days=1)
            self.current_time = self.heure_debut
        else:
            self.current_time = current_time_obj.hour + current_time_obj.minute / 60.0
        
        if self.current_date > self.date_fin:
            raise models.UserError("La période de planification est insuffisante pour tous les PFE.")