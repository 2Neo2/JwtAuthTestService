# db-up:
# 	docker compose up -d

# db-stop:
# 	docker compose stop

# db-reset:
# 	docker compose down -v

django-server:
	cd src && python3 manage.py runserver

migrations:
	cd src && python3 manage.py makemigrations

migrate:
	cd src && python3 manage.py migrate

shell:
	cd src && python3 manage.py shell

superuser:
	cd src && python3 manage.py createsuperuser

update-locale:
	cd src && python3 manage.py makemessages -l ru

compile-locale:
	cd src && python3 manage.py compilemessages

installation:
	cd src && python3 manage.py installation