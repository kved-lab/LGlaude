J'ai préparé deux fichiers : index.html (la page) et update_quotes.py (le script de cotations). Je n'ai pas pu tester le script depuis mon environnement, dont le réseau est restreint. Il lit les cotations publiques de Stooq, donc vérifiez d'abord que ça fonctionne chez vous.

Installation sur le serveur (exemple Debian/Ubuntu avec nginx)

Créer le dossier et y copier les fichiers :
bash
sudo mkdir -p /var/www/bourse
sudo cp index.html update_quotes.py /var/www/bourse/
Tester le script (Python 3 suffit, aucun paquet à installer) :
bash
python3 /var/www/bourse/update_quotes.py /var/www/bourse/data.json
cat /var/www/bourse/data.json

Si une ligne « Échec » apparaît pour un symbole, dites-le-moi et j'ajuste.

Actualiser toutes les 10 minutes avec cron (crontab -e) :
*/10 * * * * python3 /var/www/bourse/update_quotes.py /var/www/bourse/data.json
Publier avec nginx, dans /etc/nginx/sites-available/bourse :
nginx
server {
    listen 80;
    server_name votre-domaine.fr;
    root /var/www/bourse;
    index index.html;
}

Puis :

bash
sudo ln -s /etc/nginx/sites-available/bourse /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

Pour le HTTPS, ajoutez ensuite sudo certbot --nginx -d votre-domaine.fr.

Limites à connaître

Les variations sont calculées entre les deux dernières clôtures journalières, pas en intraday.
Stooq peut présenter des cotations légèrement différées, et les symboles du pétrole (cb.f, cl.f) sont à confirmer lors du test.