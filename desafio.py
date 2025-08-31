from abc import ABC, abstractmethod
from datetime import datetime


class Usuario:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def adicionar_conta(self, conta):
        self.contas.append(conta)

    def efetuar_transacao(self, conta, transacao):
        transacao.executar(conta)


class PessoaUsuario(Usuario):
    def __init__(self, nome, nascimento, cpf, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.nascimento = nascimento
        self.cpf = cpf


class Conta:
    def __init__(self, numero, titular):
        self.numero = numero
        self.agencia = "0001"
        self.titular = titular
        self.saldo = 0
        self.historico = Historico()

    @classmethod
    def criar(cls, titular, numero):
        return cls(numero, titular)

    def sacar(self, valor):
        if valor <= 0:
            print("Valor inválido para saque.")
            return False
        if valor > self.saldo:
            print("Saldo insuficiente.")
            return False
        self.saldo -= valor
        print("Saque realizado com sucesso!")
        return True

    def depositar(self, valor):
        if valor <= 0:
            print("Valor inválido para depósito.")
            return False
        self.saldo += valor
        print("Depósito realizado com sucesso!")
        return True


class ContaCorrente(Conta):
    def __init__(self, numero, titular, limite=500, max_saques=3):
        super().__init__(numero, titular)
        self.limite = limite
        self.max_saques = max_saques

    def sacar(self, valor):
        saques = sum(1 for t in self.historico.transacoes if t["tipo"] == "Saque")
        if valor > self.limite:
            print("Saque acima do limite.")
            return False
        if saques >= self.max_saques:
            print("Limite de saques atingido.")
            return False
        return super().sacar(valor)

    def __str__(self):
        return f"Agência: {self.agencia}\nConta: {self.numero}\nTitular: {self.titular.nome}"


class Historico:
    def __init__(self):
        self.transacoes = []

    def registrar(self, transacao):
        self.transacoes.append({
            "tipo": transacao.__class__.__name__,
            "valor": transacao.valor,
            "data": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        })


class TransacaoBase(ABC):
    @property
    @abstractmethod
    def valor(self):
        pass

    @abstractmethod
    def executar(self, conta):
        pass


class SaqueTransacao(TransacaoBase):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def executar(self, conta):
        if conta.sacar(self.valor):
            conta.historico.registrar(self)


class DepositoTransacao(TransacaoBase):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def executar(self, conta):
        if conta.depositar(self.valor):
            conta.historico.registrar(self)
