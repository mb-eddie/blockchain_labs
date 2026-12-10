// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.13;

contract Creature {
    uint256 public lifePoints;
    address public aggro;

    constructor() payable {
        lifePoints = 1000;
        // The creature is created with 10 wei of balance
        // This is important for the exploit, as it allows the attacker to drain the creature's balance
        // the creature's balance is used to pay for the attacker's gas fees when they call the attack function
    }

    function attack(uint256 _damage) external {
        if (aggro == address(0)) {
            aggro = msg.sender;
            // The first attacker becomes the aggro of the creature
        }

        if (_isOffBalance() && aggro != msg.sender) {
            lifePoints -= _damage;
            // If the attacker is off-balance and not the aggro, they take damage
            // This is the vulnerability that allows the attacker to drain the creature's balance
        } else {
            lifePoints -= 0;
            // If the attacker is on-balance or is the aggro, they take no damage
        }
    }

    function loot() external {
        require(lifePoints == 0, "Creature is still alive!");
        payable(msg.sender).transfer(address(this).balance);
    }

    function _isOffBalance() private view returns (bool) {
        return tx.origin != msg.sender;
    }
}
