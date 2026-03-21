import random

# Enemy class
class Enemy:
    def __init__(self, name, hp, atk, ac, hitBonus):
        self.name = name
        self.hp = hp
        self.atk = atk
        self.ac = ac
        self.hitBonus = hitBonus


# Factory for creating enemies
class UnitFactory:
    @staticmethod
    def create(unitType, playerLevel):
        scale = 1 + playerLevel * 0.06

        if unitType == 1:
            return Enemy("Warrior",
                         int(100 * scale),
                         int(15 * scale),
                         16 + int(playerLevel * 0.8),
                         random.randint(0, 3) + int(playerLevel * 0.6))

        if unitType == 2:
            return Enemy("Mage",
                         int(85 * scale),
                         int(25 * scale),
                         12 + int(playerLevel * 0.5),
                         random.randint(0, 3) + int(playerLevel * 0.6))

        if unitType == 3:
            return Enemy("Archer",
                         int(93 * scale),
                         int(20 * scale),
                         14 + int(playerLevel * 0.7),
                         random.randint(0, 3) + int(playerLevel * 0.6))

    @staticmethod
    def create_random(playerLevel):
        return UnitFactory.create(random.randint(1, 3), playerLevel)

    @staticmethod
    def spawnNumbers(playerLevel):
        if playerLevel <= 5:
            count = 1
        elif playerLevel <= 10:
            count = 3
        elif playerLevel <= 20:
            count = 8
        else:
            count = int(playerLevel * 0.5)

        return [UnitFactory.create_random(playerLevel) for _ in range(count)]


# Player class
class Hero:
    def __init__(self, name, hp, atk, level, heroClass, ac, hitBonus):
        self.name = name
        self.hp = hp
        self.maxHp = hp
        self.atk = atk
        self.level = level
        self.heroClass = heroClass
        self.ac = ac
        self.hitBonus = hitBonus

        self.defending = False

        # Temporary perks
        self.tempAtkMult = 1.0
        self.tempACBonus = 0
        self.bonusAttacks = 0

        # XP
        self.xp = 0
        self.xpToNext = 50

    def gainXp(self, amount):
        print(f"You gained {amount} XP")
        self.xp += amount
        while self.xp >= self.xpToNext:
            self.xp -= self.xpToNext
            self.levelUp()

    def levelUp(self):
        self.level += 1
        print(f"Level Up! You are now level {self.level}")

        self.xpToNext = self.level * 50
        self.maxHp = int(self.maxHp * 1.1)
        self.hp = self.maxHp
        self.atk = int(self.atk * 1.1)

        # Balanced AC scaling
        if self.level % 5 == 0:
            self.ac += 1

        self.hitBonus += 1 if self.level % 3 == 0 else 0

        self.abilities()

    def abilities(self):
        if self.heroClass == "barbarian":
            self.atk = int(self.atk * 1.05)
            self.maxHp = int(self.maxHp * 1.02)
            self.hp = self.maxHp

        elif self.heroClass == "mage":
            self.atk = int(self.atk * 1.08)

        elif self.heroClass == "archer":
            self.atk = int(self.atk * 1.07)
            self.maxHp = int(self.maxHp * 1.01)
            self.hp = self.maxHp


# Combat system
class CombatSystem:
    def attack(self, attacker, target):
        roll = random.randint(1, 20)
        total = roll + attacker.hitBonus
        damage = int(attacker.atk * getattr(attacker, "tempAtkMult", 1.0))

        print(f"{attacker.name} rolls {roll} + {attacker.hitBonus} = {total}")

        if roll == 20:
            damage *= 2
            target.hp -= damage
            print(f"CRIT! {target.name} takes {damage} damage.")
            return True

        if total >= target.ac:
            target.hp -= damage
            print(f"Hit! {target.name} takes {damage} damage.")
            return True

        print("Miss!")
        return False


# Facade
class GameFacade:
    def __init__(self):
        self.combat = CombatSystem()

    def performAttack(self, attacker, target):
        return self.combat.attack(attacker, target)


# States
class GameState:
    def execute(self, battle):
        pass


class PlayerTurn(GameState):
    def execute(self, battle):
        print("\nYour turn:")
        print("1. Attack")
        print("2. Defend")

        action = input("> ")

        if action == "2":
            battle.player.defending = True
            print("You prepare to defend.")
            battle.state = EnemyTurn()
            return

        num_attacks = max(1, battle.player.level // 5)
        if battle.player.bonusAttacks and len(battle.enemies) > 1:
            num_attacks += 1

        for i in range(num_attacks):
            if not battle.enemies:
                break

            # AoE
            if battle.player.level >= 10 and len(battle.enemies) > 1:
                targets = random.sample(battle.enemies, min(2, len(battle.enemies)))
            else:
                targets = [random.choice(battle.enemies)]

            for target in targets:
                hit = battle.facade.performAttack(battle.player, target)

                if hit and target.hp <= 0:
                    print(f"{target.name} defeated!")
                    battle.player.gainXp(20 + battle.player.level * 3)
                    battle.enemies.remove(target)

                    if not battle.enemies:
                        battle.finished = True
                        battle.player.hp = battle.player.maxHp
                        return

        battle.state = EnemyTurn()


class EnemyTurn(GameState):
    def execute(self, battle):
        attacker = random.choice(battle.enemies)

        original_ac = battle.player.ac
        battle.player.ac += battle.player.tempACBonus

        if battle.player.defending:
            battle.player.ac += 3
            print("Defense increased!")

        hit = battle.facade.performAttack(attacker, battle.player)

        battle.player.ac = original_ac
        battle.player.defending = False

        if hit:
            print(f"HP: {battle.player.hp}")

        battle.state = PlayerTurn()


# Battle
class Battle:
    def __init__(self, player, enemies):
        self.player = player
        self.enemies = enemies
        self.facade = GameFacade()
        self.state = PlayerTurn()
        self.finished = False

    def step(self):
        self.state.execute(self)


# Goddess perks
def goddessBlessing(player):
    print("\nChoose a blessing:")
    print("1. Strength (+15% damage)")
    print("2. Protection (+2 AC)")
    print("3. Fury (+1 attack vs groups)")

    choice = input("> ")

    if choice == "1":
        player.tempAtkMult = 1.15
    elif choice == "2":
        player.tempACBonus = 2
    elif choice == "3":
        player.bonusAttacks = 1


# Game loop
def gameLoop(player):
    while True:
        goddessBlessing(player)

        enemies = UnitFactory.spawnNumbers(player.level)
        battle = Battle(player, enemies)

        while not battle.finished and player.hp > 0:
            battle.step()

        if player.hp <= 0:
            print("Game Over")
            break

        # Reset perks
        player.tempAtkMult = 1.0
        player.tempACBonus = 0
        player.bonusAttacks = 0

        print(f"Stats: HP {player.maxHp}, ATK {player.atk}, LVL {player.level}")

        if input("Continue? (y/n): ") != "y":
            break


# Setup
heroClass = input("Choose class (barbarian/mage/archer): ").lower()
name = input("Name: ")

if heroClass == "barbarian":
    player = Hero(name, 120, 20, 1, heroClass, random.randint(13, 16), random.randint(0, 5))
elif heroClass == "mage":
    player = Hero(name, 95, 35, 1, heroClass, random.randint(9, 13), random.randint(0, 5))
else:
    player = Hero(name, 110, 30, 1, heroClass, random.randint(10, 15), random.randint(0, 5))

gameLoop(player)