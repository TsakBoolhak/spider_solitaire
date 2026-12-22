class HorizontalStack:
    CARD_OFFSET = 15

    @classmethod
    def get_card_offsets(cls, card_count, reverse=False):
        offsets = []

        for index in range(card_count):
            if reverse:
                index = card_count - index - 1

            offsets.append(index * cls.CARD_OFFSET)

        return offsets