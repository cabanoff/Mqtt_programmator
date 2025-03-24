# MQTT_GUI


## To do list
- [ ] Добавить сообщения и обрабоку ситуации, когда нет загружаемых .bin chunks
- [ ] Контроль допустимых опций в командах
- [ ] Добавить статус соединения в статусбар


## Add your files

- [ ] [Create](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#create-a-file) or [upload](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#upload-a-file) files
- [ ] [Add files using the command line](https://docs.gitlab.com/ee/gitlab-basics/add-file.html#add-a-file-using-the-command-line) or push an existing Git repository with the following command:

```
cd existing_repo
git remote add origin http://gitlab.itproblog.ru/AlexKab/mqtt_gui.git
git branch -M main
git push -uf origin main
```

## Integrate with your tools

- [ ] [Set up project integrations](http://gitlab.itproblog.ru/AlexKab/mqtt_gui/-/settings/integrations)

## Collaborate with your team

- [ ] [Invite team members and collaborators](https://docs.gitlab.com/ee/user/project/members/)
- [ ] [Create a new merge request](https://docs.gitlab.com/ee/user/project/merge_requests/creating_merge_requests.html)
- [ ] [Automatically close issues from merge requests](https://docs.gitlab.com/ee/user/project/issues/managing_issues.html#closing-issues-automatically)
- [ ] [Enable merge request approvals](https://docs.gitlab.com/ee/user/project/merge_requests/approvals/)
- [ ] [Set auto-merge](https://docs.gitlab.com/ee/user/project/merge_requests/merge_when_pipeline_succeeds.html)

## Test and Deploy

Use the built-in continuous integration in GitLab.

- [ ] [Get started with GitLab CI/CD](https://docs.gitlab.com/ee/ci/quick_start/index.html)
- [ ] [Analyze your code for known vulnerabilities with Static Application Security Testing (SAST)](https://docs.gitlab.com/ee/user/application_security/sast/)
- [ ] [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/ee/topics/autodevops/requirements.html)
- [ ] [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/ee/user/clusters/agent/)
- [ ] [Set up protected environments](https://docs.gitlab.com/ee/ci/environments/protected_environments.html)

***


## Description
Программирование УСХОПД, изменение параметров УСХОПД, удалённое управление.
Подключение к MQTT серверу, 

## Badges
On some READMEs, you may see small images that convey metadata, such as whether or not all the tests are passing for the project. You can use Shields to add some to your README. Many services also have instructions for adding a badge.

## Visuals
Depending on what you are making, it can be a good idea to include screenshots or even a video (you'll frequently see GIFs rather than actual videos). Tools like ttygif can help, but check out Asciinema for a more sophisticated method.

## Installation
# convert Qt designer .ui file into .py file
pyuic6 -x design.ui -o design.py


# Make .exe file
pip install pyinstaller
pyinstaller --name=some_name --onefile --windowed main.py
or
pyinstaller USHOPDprogrammer.spec

# save dependencies
pip freeze > requirements.txt 
# install dependencies
pip install - r requirements.txt

## Usage
Для настроек сервера MQTT нужен INI файл с полями 
"MQTT_ADDR" : "server.ru",
"MQTT_USER" : "username",
"MQTT_PSWD" : "password",
"MQTT_PORT" : 12345

Для команд rw rwa нужен INI файл с конфигурационными параметрами

Для прошивки УСХОПД нужен .bin файл с прошивкой


## Support


## Roadmap
If you have ideas for releases in the future, it is a good idea to list them in the README.


