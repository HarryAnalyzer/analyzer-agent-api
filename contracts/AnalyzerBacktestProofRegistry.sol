// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

/// @title AnalyzerBacktestProofRegistry
/// @notice Append-only, zero-custody SHA-256 fingerprint registry for deterministic
///         Analyzer Finance signals, strategy backtests, and 250-combo TP/SL optimizations.
/// @dev Holds zero funds (no payable functions, no token transfers, no external calls).
contract AnalyzerBacktestProofRegistry {
    struct ProofRecord {
        bytes32 datasetHash;
        uint64 anchoredAt;
        address anchoredBy;
        bool official;
        string product;
        string referenceId;
    }

    struct UserReceipt {
        bytes32 orderHash;
        uint64 anchoredAt;
        string product;
    }

    address public constant OWNER = 0x46f0Dd464C7884dB16d0eC46F779971CfE132f99;
    address public attester;

    uint256 public totalOfficialProofs;
    uint256 public totalUserReceipts;

    mapping(bytes32 => ProofRecord) private _officialProofs;
    mapping(address => mapping(bytes32 => UserReceipt)) private _userReceipts;

    event AttesterUpdated(address indexed previousAttester, address indexed newAttester);
    event ProofAnchored(
        bytes32 indexed reportSha256,
        bytes32 indexed datasetHash,
        address indexed anchoredBy,
        bool official,
        string product,
        string referenceId,
        uint64 anchoredAt
    );

    error Unauthorized();
    error InvalidAddress();
    error EmptyReportHash();
    error AlreadyAnchored(bytes32 reportSha256);
    error InvalidStringLength();
    error BatchLengthMismatch();
    error BatchTooLarge();

    modifier onlyOwnerOrAttester() {
        if (msg.sender != OWNER && msg.sender != attester) revert Unauthorized();
        _;
    }

    constructor() {
        attester = msg.sender;
        emit AttesterUpdated(address(0), msg.sender);
    }

    function setAttester(address newAttester) external onlyOwnerOrAttester {
        if (newAttester == address(0)) revert InvalidAddress();
        address previous = attester;
        attester = newAttester;
        emit AttesterUpdated(previous, newAttester);
    }

    function anchorOfficialProof(
        bytes32 reportSha256,
        bytes32 datasetHash,
        string calldata product,
        string calldata referenceId
    ) external onlyOwnerOrAttester {
        _anchorOfficial(reportSha256, datasetHash, product, referenceId);
    }

    function anchorOfficialBatch(
        bytes32[] calldata reportHashes,
        bytes32[] calldata datasetHashes,
        string[] calldata products,
        string[] calldata referenceIds
    ) external onlyOwnerOrAttester {
        uint256 len = reportHashes.length;
        if (len == 0 || len != datasetHashes.length || len != products.length || len != referenceIds.length) {
            revert BatchLengthMismatch();
        }
        if (len > 50) revert BatchTooLarge();
        for (uint256 i = 0; i < len; ++i) {
            _anchorOfficial(reportHashes[i], datasetHashes[i], products[i], referenceIds[i]);
        }
    }

    function anchorReceipt(
        bytes32 reportSha256,
        bytes32 orderHash,
        string calldata product
    ) external {
        if (reportSha256 == bytes32(0)) revert EmptyReportHash();
        uint256 pLen = bytes(product).length;
        if (pLen == 0 || pLen > 32) revert InvalidStringLength();
        if (_userReceipts[msg.sender][reportSha256].anchoredAt != 0) revert AlreadyAnchored(reportSha256);

        uint64 ts = uint64(block.timestamp);
        _userReceipts[msg.sender][reportSha256] = UserReceipt({
            orderHash: orderHash,
            anchoredAt: ts,
            product: product
        });
        unchecked {
            ++totalUserReceipts;
        }
        emit ProofAnchored(reportSha256, orderHash, msg.sender, false, product, "", ts);
    }

    function verifyOfficialProof(bytes32 reportSha256)
        external
        view
        returns (bool exists, ProofRecord memory record)
    {
        record = _officialProofs[reportSha256];
        exists = record.anchoredAt != 0;
    }

    function verifyUserReceipt(address account, bytes32 reportSha256)
        external
        view
        returns (bool exists, bytes32 orderHash, uint64 anchoredAt, string memory product)
    {
        UserReceipt storage r = _userReceipts[account][reportSha256];
        exists = r.anchoredAt != 0;
        orderHash = r.orderHash;
        anchoredAt = r.anchoredAt;
        product = r.product;
    }

    function _anchorOfficial(
        bytes32 reportSha256,
        bytes32 datasetHash,
        string calldata product,
        string calldata referenceId
    ) internal {
        if (reportSha256 == bytes32(0)) revert EmptyReportHash();
        uint256 pLen = bytes(product).length;
        uint256 rLen = bytes(referenceId).length;
        if (pLen == 0 || pLen > 32 || rLen == 0 || rLen > 64) revert InvalidStringLength();
        if (_officialProofs[reportSha256].anchoredAt != 0) revert AlreadyAnchored(reportSha256);

        uint64 ts = uint64(block.timestamp);
        _officialProofs[reportSha256] = ProofRecord({
            datasetHash: datasetHash,
            anchoredAt: ts,
            anchoredBy: msg.sender,
            official: true,
            product: product,
            referenceId: referenceId
        });
        unchecked {
            ++totalOfficialProofs;
        }
        emit ProofAnchored(reportSha256, datasetHash, msg.sender, true, product, referenceId, ts);
    }
}
