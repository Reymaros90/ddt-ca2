# Task 1 – Blockchain Technology in Taxi Services

## 1.1 Purpose and potential applications of blockchain

Blockchain is a shared digital ledger in which transactions are recorded in cryptographically linked blocks. Hashing, digital signatures and consensus mechanisms help participants verify records and detect unauthorised alterations. Its purpose extends beyond cryptocurrency: it can support the exchange and verification of information between parties without relying entirely on a single central record keeper (Yaga et al., 2018).

For UrbanMove Taxi Services, blockchain could provide an auditable record of selected booking and payment transactions. A smart contract could hold a passenger's agreed test fare and release it to the designated driver when the required journey confirmation is submitted. The contract applies predefined rules to transactions, but cannot independently establish whether a physical journey has occurred (ethereum.org, 2026).

### Comparison with traditional taxi management systems

| Area | Traditional system | Potential blockchain application | Advantage | Limitation |
| --- | --- | --- | --- | --- |
| Passenger bookings | Booking records held in the company's application database. | Record a booking reference and status transitions. | A traceable history of booking changes. | Transaction fees and confirmation delays may be unsuitable for time-sensitive booking operations on a public network. |
| Passenger databases | Customer information stored and managed centrally. | Retain personal information off-chain; minimise on-chain identifiers. | Reduces unnecessary replication of sensitive information. | Wallet addresses and transaction metadata may still identify or link passengers. |
| Payment systems | Cash, cards or a conventional payment processor. | A smart contract holds and releases an agreed test fare. | Transparent payment conditions and a verifiable transaction record. | Key loss, contract defects, variable network fees and cryptocurrency volatility can introduce new risks. |
| Driver records | Driver profiles and licence information maintained in a central system. | Record a verification status or reference after authorised checks. | A record of verification decisions that is harder to alter retrospectively. | A blockchain cannot independently verify a driver's identity, licence validity or subsequent revocation. |
| Journey tracking | GPS and journey history stored in the operator's database. | Record selected journey milestones or integrity proofs instead of raw location data. | Helps verify whether a recorded journey record has been altered. | Incorrect location data can still be submitted; continuous tracking on-chain would create privacy and performance concerns. |

A blockchain is not automatically superior to a conventional database. Wüst and Gervais (2018) distinguish between permissioned and permissionless blockchains and centrally managed databases when evaluating suitability. If UrbanMove is the only trusted organisation managing bookings, a traditional database may be simpler and cheaper. Blockchain is most relevant where parties benefit from independently verifiable payment rules or a shared audit trail. The proposed approach therefore uses blockchain selectively rather than replacing every taxi-management function.

## 1.2 Social, ethical and legal implications

**Passenger trust and transparency.** A traceable booking and payment history could make it easier for passengers and drivers to understand the status of a transaction. However, transparent records do not guarantee that the information originally submitted is accurate. Passengers should receive clear explanations of payment conditions and should not be required to understand blockchain or manage cryptocurrency in order to access an essential transport service.

**Privacy and location data.** Passenger names, telephone numbers, pickup addresses, destinations and detailed GPS histories should not be written directly to an immutable ledger. Such information may reveal sensitive aspects of a person's movements and behaviour. Any necessary personal information should be handled separately with appropriate access controls, retention limits and deletion procedures. Hashes and wallet addresses should not be assumed to be anonymous if they can be linked to individuals.

**Data security.** Digital signatures authenticate control of an account, while cryptographic hashes help detect changes to recorded information. Neither mechanism alone provides confidentiality or proves a person's real-world identity. UrbanMove would need appropriate encryption, access management, secure key handling and smart contract testing. An incorrectly designed contract could lock funds or release them under unintended conditions.

**GDPR and Irish Data Protection Act 2018.** For a real deployment involving personal data, UrbanMove would need an appropriate lawful basis for processing under GDPR Article 6 and follow the principles of Article 5, including purpose limitation, data minimisation and storage limitation. The difficulty of removing blockchain records creates a potential conflict with the qualified right to erasure under Article 17. Data protection by design under Article 25 and security measures under Article 32 should be considered from the beginning. A data protection impact assessment would be required where the proposed processing is likely to result in a high risk to individuals (Article 35). The Irish Data Protection Act 2018 supplements the GDPR framework in Ireland and establishes the Data Protection Commission (European Union, 2016; Ireland, 2018). Keeping personal data off-chain reduces risk but does not itself establish compliance.

**Irish taxi-service regulations.** The National Transport Authority (NTA) regulates small public service vehicle (SPSV) booking services under the Taxi Regulation Acts 2013 and 2016. Where UrbanMove operates as a dispatch operator, it would need the appropriate licence, current driver and vehicle licence records, a complaints process and accessible booking records. A blockchain payment record cannot replace regulated taximeter fare requirements or the required taxi receipt. Irish taxis must also accept cash and card payments; a real service could not require blockchain payments as the sole option (National Transport Authority, n.d.; Transport for Ireland, n.d.). The fixed test fare used in the proposed prototype is a demonstration of payment logic, not a production fare-calculation system.

## Conclusion

Blockchain could improve the traceability of taxi bookings and the integrity of selected journey and payment records. Nevertheless, its effectiveness depends on reliable inputs, clear business rules, careful handling of personal data and a justified need for shared verification. UrbanMove should explore blockchain as a complementary technology rather than assume that decentralisation alone resolves every operational, security or regulatory challenge.

## References

Technical references (three):

- ethereum.org (2026) *Introduction to smart contracts*. Available at: https://ethereum.org/developers/docs/smart-contracts/ (Accessed: 10 December 2026).
- Wüst, K. and Gervais, A. (2018) 'Do you need a blockchain?', *2018 Crypto Valley Conference on Blockchain Technology*. IEEE. Available at: https://doi.org/10.1109/CVCBT.2018.00011.
- Yaga, D., Mell, P., Roby, N. and Scarfone, K. (2018) *Blockchain Technology Overview*. NISTIR 8202. National Institute of Standards and Technology. Available at: https://doi.org/10.6028/NIST.IR.8202.

Official legal and regulatory sources (additional):

- European Union (2016) *Regulation (EU) 2016/679 (General Data Protection Regulation)*. Available at: https://eur-lex.europa.eu/eli/reg/2016/679/
- Ireland (2018) *Data Protection Act 2018*. Available at: https://www.irishstatutebook.ie/eli/2018/act/7/enacted/en/html
- National Transport Authority (n.d.) *Dispatch operator licensing*. Available at: https://www.nationaltransport.ie/taxi/dispatch-operator-licensing/
- Transport for Ireland (n.d.) *Customer information*. Available at: https://www.transportforireland.ie/getting-around/by-taxi/customer-information/