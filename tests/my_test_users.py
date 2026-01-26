from http import HTTPStatus

import pytest

from app.schemas import UserPublic


@pytest.mark.describe("Operações de usuário")
# @pytest.mark.asyncio  # Marca todos os métodos como async
class TestUser:
    def test_create_user(self, client):
        payload = {
            "username": "alice",
            "email": "alice@example.com",
            "password": "secret",
        }
        # 1.

        response = client.post(url="/users/", json=payload)

        data = response.json()  # Pega o JSON da resposta

        assert response.status_code == HTTPStatus.CREATED
        assert isinstance(
            data.pop("id"), int
        )  # Remove o ID do dict e verifica se ele é um int
        assert data == {
            "username": "alice",
            "email": "alice@example.com",
        }  # Agora o dict "data" não tem mais o ID, e podemos comparar o resto

    def test_read_users_list(self, client, token):
        response = client.get(
            url="/users/", headers={"Authorization": f"Bearer {token}"}
        )

        # Validando o formato da lista usando o schema existente
        users = response.json()["users"]

        assert response.status_code == HTTPStatus.OK
        assert len(users) > 0
        assert UserPublic.model_validate(users[0])

    def test_update_user(self, client, user, token):
        # 1. Define os novos dados
        payload = {
            "username": "iurikillzone@gmail.com",
            "password": "123",
        }

        # 2. Faz a atualização
        response = client.patch(
            url=f"/users/{user.id}",
            headers={"Authorization": f"Bearer {token}"},
            json=payload,
        )

        # 3. Valida se deu certo
        assert response.status_code == HTTPStatus.OK
        assert response.json() == {
            "username": "iurikillzone@gmail.com",
            "password": "123",
        }

    def test_delete_user(self, client, user, token):
        response = client.delete(
            url=f"/user/{user.id}", headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == HTTPStatus.OK
        assert response.json() == {"message": "User deleted"}
