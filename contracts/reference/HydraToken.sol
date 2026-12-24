// SPDX-License-Identifier: MIT
pragma solidity 0.8.24;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {ERC20Burnable} from "@openzeppelin/contracts/token/ERC20/extensions/ERC20Burnable.sol";
import {ERC20Permit} from "@openzeppelin/contracts/token/ERC20/extensions/ERC20Permit.sol";
import {ERC20Votes} from "@openzeppelin/contracts/token/ERC20/extensions/ERC20Votes.sol";
import {Nonces} from "@openzeppelin/contracts/utils/Nonces.sol";

/**
 * @title HydraToken (HYDRA)
 * @author Daryell Lee McFarland — HYDRA Advanced Intelligence Labs (H.A.I.L.) & Sentinel Corporation
 * @notice Fixed-cap 100,000,000 HYDRA ERC-20 platform & governance token on Base Mainnet (Chain ID 8453).
 *         Zero mint authority after genesis, zero transfer taxes, zero pause/blacklist privileges.
 *         Includes EIP-2612 Permit, EIP-5805 Votes, ERC20Burnable, batchDisperse, and on-chain token metadata.
 */
contract HydraToken is ERC20, ERC20Burnable, ERC20Permit, ERC20Votes {
    string public constant PROTOCOL = "HYDRA Advanced Intelligence Labs";
    uint256 public constant MAX_SUPPLY = 100_000_000 * 1e18;

    error NotAdmin();
    error ZeroAddress();
    error LengthMismatch();
    error MetadataLocked();

    address private immutable _originalAdmin;
    address private _admin;
    string private _image;
    string private _metadata;
    string private _context;
    bool private _verified;
    bool private _metadataLocked;

    event Verified(address indexed admin, address indexed token);
    event UpdateImage(string image);
    event UpdateMetadata(string metadata);
    event UpdateAdmin(address indexed oldAdmin, address indexed newAdmin);
    event MetadataPermanentlyLocked(address indexed admin);

    constructor(
        string memory name_,
        string memory symbol_,
        address treasury_,
        string memory image_,
        string memory metadata_,
        string memory context_
    ) ERC20(name_, symbol_) ERC20Permit(name_) {
        if (treasury_ == address(0)) revert ZeroAddress();
        _originalAdmin = treasury_;
        _admin = treasury_;
        _image = image_;
        _metadata = metadata_;
        _context = context_;
        _verified = true;

        _mint(treasury_, MAX_SUPPLY);
        emit Verified(treasury_, address(this));
    }

    function updateAdmin(address newAdmin_) external {
        if (msg.sender != _admin) revert NotAdmin();
        if (newAdmin_ == address(0)) revert ZeroAddress();
        address old = _admin;
        _admin = newAdmin_;
        emit UpdateAdmin(old, newAdmin_);
    }

    function updateImage(string calldata image_) external {
        if (msg.sender != _admin) revert NotAdmin();
        if (_metadataLocked) revert MetadataLocked();
        _image = image_;
        emit UpdateImage(image_);
    }

    function updateMetadata(string calldata metadata_) external {
        if (msg.sender != _admin) revert NotAdmin();
        if (_metadataLocked) revert MetadataLocked();
        _metadata = metadata_;
        emit UpdateMetadata(metadata_);
    }

    function lockMetadata() external {
        if (msg.sender != _admin) revert NotAdmin();
        _metadataLocked = true;
        emit MetadataPermanentlyLocked(msg.sender);
    }

    function batchDisperse(address[] calldata recipients, uint256[] calldata amounts) external {
        uint256 len = recipients.length;
        if (len != amounts.length) revert LengthMismatch();
        for (uint256 i = 0; i < len; ++i) {
            _transfer(msg.sender, recipients[i], amounts[i]);
        }
    }

    function admin() external view returns (address) {
        return _admin;
    }

    function originalAdmin() external view returns (address) {
        return _originalAdmin;
    }

    function isVerified() external view returns (bool) {
        return _verified;
    }

    function isMetadataLocked() external view returns (bool) {
        return _metadataLocked;
    }

    function imageUrl() external view returns (string memory) {
        return _image;
    }

    function metadata() external view returns (string memory) {
        return _metadata;
    }

    function context() external view returns (string memory) {
        return _context;
    }

    function clock() public view override returns (uint48) {
        return uint48(block.timestamp);
    }

    // solhint-disable-next-line func-name-mixedcase
    function CLOCK_MODE() public pure override returns (string memory) {
        return "mode=timestamp";
    }

    function _update(address from, address to, uint256 value) internal override(ERC20, ERC20Votes) {
        super._update(from, to, value);
    }

    function nonces(address owner) public view override(ERC20Permit, Nonces) returns (uint256) {
        return super.nonces(owner);
    }
}
