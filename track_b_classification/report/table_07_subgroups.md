## Table 7. Reliability of LogReg with S1 in subgroups

| Group | n | Flourishing | Majority CA | CA | Precision | Recall | Specificity | GPS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All children | 32,934 | 57.7% | 0.577 | 0.781 (0.776-0.785) | 0.778 (0.773-0.784) | 0.866 (0.861-0.871) | 0.664 (0.657-0.672) | 0.766 (0.761-0.771) |
| Special health care needs: Yes | 10,205 | 34.1% | 0.659 | 0.805 (0.797-0.812) | 0.724 (0.708-0.739) | 0.690 (0.675-0.706) | 0.864 (0.856-0.872) | 0.773 (0.764-0.782) |
| Special health care needs: No | 22,729 | 68.2% | 0.682 | 0.770 (0.764-0.775) | 0.789 (0.782-0.795) | 0.905 (0.901-0.910) | 0.479 (0.467-0.490) | 0.679 (0.671-0.688) |
| Autism: Never | 31,242 | 59.7% | 0.597 | 0.775 (0.771-0.780) | 0.779 (0.774-0.785) | 0.871 (0.866-0.876) | 0.634 (0.625-0.642) | 0.753 (0.748-0.758) |
| Autism: Told before, not current | 62 \* | 38.7% | 0.613 | 0.806 (0.710-0.903) | 0.750 (0.560-0.913) | 0.750 (0.567-0.913) | 0.842 (0.717-0.947) | 0.793 (0.673-0.891) |
| Autism: Current | 1,441 | 13.7% | 0.863 | 0.894 (0.877-0.909) | 0.686 (0.600-0.767) | 0.419 (0.351-0.489) | 0.969 (0.959-0.978) | 0.670 (0.609-0.723) |
| Autism: Missing | 189 | 53.4% | 0.534 | 0.767 (0.704-0.825) | 0.739 (0.661-0.815) | 0.871 (0.802-0.933) | 0.648 (0.545-0.744) | 0.759 (0.691-0.818) |
| Risk domains: 0 | 11,258 | 75.5% | 0.755 | 0.791 (0.784-0.799) | 0.809 (0.801-0.817) | 0.947 (0.943-0.952) | 0.309 (0.292-0.327) | 0.567 (0.549-0.585) |
| Risk domains: 1 | 11,127 | 60.7% | 0.607 | 0.758 (0.750-0.766) | 0.770 (0.761-0.780) | 0.857 (0.848-0.865) | 0.606 (0.592-0.621) | 0.730 (0.721-0.739) |
| Risk domains: 2 | 6,661 | 40.1% | 0.599 | 0.778 (0.768-0.788) | 0.723 (0.705-0.739) | 0.724 (0.707-0.741) | 0.814 (0.801-0.826) | 0.766 (0.756-0.777) |
| Risk domains: 3 | 3,475 | 23.8% | 0.762 | 0.822 (0.809-0.834) | 0.650 (0.614-0.685) | 0.543 (0.509-0.577) | 0.909 (0.898-0.919) | 0.709 (0.686-0.732) |
| Risk domains: Missing | 413 | 57.6% | 0.576 | 0.789 (0.748-0.828) | 0.763 (0.712-0.811) | 0.920 (0.884-0.953) | 0.611 (0.536-0.682) | 0.768 (0.720-0.810) |

Values come from the pooled out-of-fold predictions, with 95% intervals from 10,000 bootstrap samples of the children in the group (seed 464). The intervals take the fitted models as given and do not use the survey weights. The positive class is `flourishing_all4 = 1`. Majority CA is the accuracy of always predicting the more common class in the group. CA depends on how common flourishing is, so it should be read next to this value. GPS follows the working assumption in Table 6. \* marks a group with fewer than 100 children. Risk domains are the medical, social and relational domains of the Whole Child Risk Index. The three group variables are also features of the model. The groups overlap between variables, and the differences are descriptive. A wide interval, as in the smallest groups, does not support a firm conclusion.
