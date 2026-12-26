## Table 7. Reliability of LogReg with S1 in subgroups

| Group | n | Flourishing | Majority CA | CA | Precision | Recall | Specificity | GPS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All children | 32,934 | 57.7% | 0.577 | 0.781 | 0.778 | 0.866 | 0.664 | 0.766 |
| Special health care needs: Yes | 10,205 | 34.1% | 0.659 | 0.805 | 0.724 | 0.690 | 0.864 | 0.773 |
| Special health care needs: No | 22,729 | 68.2% | 0.682 | 0.770 | 0.789 | 0.905 | 0.479 | 0.679 |
| Autism: Never | 31,242 | 59.7% | 0.597 | 0.775 | 0.779 | 0.871 | 0.634 | 0.753 |
| Autism: Told before, not current | 62 \* | 38.7% | 0.613 | 0.806 | 0.750 | 0.750 | 0.842 | 0.793 |
| Autism: Current | 1,441 | 13.7% | 0.863 | 0.894 | 0.686 | 0.419 | 0.969 | 0.670 |
| Autism: Missing | 189 | 53.4% | 0.534 | 0.767 | 0.739 | 0.871 | 0.648 | 0.759 |
| Risk domains: 0 | 11,258 | 75.5% | 0.755 | 0.791 | 0.809 | 0.947 | 0.309 | 0.567 |
| Risk domains: 1 | 11,127 | 60.7% | 0.607 | 0.758 | 0.770 | 0.857 | 0.606 | 0.730 |
| Risk domains: 2 | 6,661 | 40.1% | 0.599 | 0.778 | 0.723 | 0.724 | 0.814 | 0.766 |
| Risk domains: 3 | 3,475 | 23.8% | 0.762 | 0.822 | 0.650 | 0.543 | 0.909 | 0.709 |
| Risk domains: Missing | 413 | 57.6% | 0.576 | 0.789 | 0.763 | 0.920 | 0.611 | 0.768 |

Values come from the pooled out-of-fold predictions. The appendix gives their 95% intervals. The positive class is `flourishing_all4 = 1`. Majority CA is the accuracy of always predicting the more common class in the group. CA depends on how common flourishing is, so it should be read next to this value. GPS follows the working assumption in Table 6. \* marks a group with fewer than 100 children. Risk domains are the medical, social and relational domains of the Whole Child Risk Index. The three group variables are also features of the model. The groups overlap between variables, and the differences are descriptive.
